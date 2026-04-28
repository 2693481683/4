import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import json
import os
import random
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple

class StoryLine:
    TRUTH = "truth"
    ADVENTURE = "adventure"
    MYSTERY = "mystery"

class Ending:
    TRUE_KNOWLEDGE_GUARDIAN = "true_guardian"
    ADVENTURER = "adventurer"
    MASTER_DETECTIVE = "detective"
    SCHOLAR = "scholar"
    BETRAYAL = "betrayal"
    SACRIFICE = "sacrifice"
    TIMELESS = "timeless"
    REVELATION = "revelation"

class Difficulty:
    EASY = "easy"
    NORMAL = "normal"
    HARD = "hard"

class Achievement:
    def __init__(self, aid: str, name: str, description: str, icon: str = "🏆"):
        self.id = aid
        self.name = name
        self.description = description
        self.icon = icon
        self.unlocked = False
        self.unlocked_at = None

class Clue:
    def __init__(self, cid: str, name: str, description: str, 
                 related_puzzles: List[str] = None, combinable: bool = False):
        self.id = cid
        self.name = name
        self.description = description
        self.related_puzzles = related_puzzles or []
        self.combinable = combinable
        self.combination_pairs = []

class Puzzle:
    def __init__(self, pid: str, name: str, ptype: str, difficulty: int,
                 answer: Any, hints: List[str], required_clues: List[str] = None):
        self.id = pid
        self.name = name
        self.type = ptype
        self.difficulty = difficulty
        self.answer = answer
        self.hints = hints
        self.required_clues = required_clues or []
        self.solved = False
        self.hint_used = 0

class StoryNode:
    def __init__(self, nid: str, text: str, options: List[Dict], 
                 clue: Dict = None, puzzle: Dict = None, 
                 check_clue: Dict = None, is_ending: bool = False,
                 story_branch: str = None, character: str = None,
                 emotion: str = "neutral", hidden: bool = False,
                 tag: str = None):
        self.id = nid
        self.text = text
        self.options = options
        self.clue = clue
        self.puzzle = puzzle
        self.check_clue = check_clue
        self.is_ending = is_ending
        self.story_branch = story_branch
        self.character = character
        self.emotion = emotion
        self.hidden = hidden
        self.tag = tag

class GameData:
    def __init__(self):
        self.clues = {}
        self.puzzles = {}
        self.story_nodes = {}
        self.achievements = {}
        self.clue_combinations = {}
        self.ending_requirements = {}
        self._init_data()
    
    def _init_data(self):
        self._init_clues()
        self._init_puzzles()
        self._init_achievements()
        self._init_clue_combinations()
        self._init_ending_requirements()
        self._init_story_nodes()
    
    def _init_clues(self):
        clues_list = [
            ("painting_hint", "画中的数字", "画框角落刻着奇怪的数字：4、7、0", ["desk_password"], False),
            ("rusty_key", "生锈的铜钥匙", "一把古老的钥匙，上面刻着奇怪的符文", ["main_door", "chest_lock"], False),
            ("anagram_letters", "字母碎片", "散落的字母卡片：R、E、B、L、A、M、E、R", ["anagram_puzzle"], True),
            ("magnifying_glass", "精致放大镜", "可以看清微小的细节", ["hidden_text", "tiny_writing"], False),
            ("map_hint", "地图坐标", "北纬29°，东经116° - 庐山", ["map_box"], False),
            ("study_keys", "书房钥匙串", "三把不同的钥匙，分别标记着：过、现、未", ["study_doors"], False),
            ("year_hint", "神秘年份", "1990 - 似乎与什么有关", ["safe_password"], False),
            ("secret_document", "守护者密令", "记录着知识守护者组织的秘密", ["final_decision"], False),
            ("old_diary", "破旧日记", "前任守护者的日记，充满悲伤的故事", [], False),
            ("mysterious_coin", "神秘金币", "一面刻着眼睛，一面刻着书籍", [], True),
            ("mirror_shard", "镜子碎片", "映照出不是你自己的倒影", [], True),
            ("clock_hand", "遗失的时针", "古老时钟的时针，指向某个特定时间", ["clock_puzzle"], False),
            ("color_runes", "彩色符文", "红、蓝、绿三种颜色的神秘符文", ["color_puzzle"], False),
            ("music_box_key", "八音盒钥匙", "一把小巧的金色钥匙", ["music_box"], False),
            ("final_key", "最终之钥", "由多种碎片组合而成的神秘钥匙", ["final_door"], False),
        ]
        
        for cid, name, desc, related, combinable in clues_list:
            self.clues[cid] = Clue(cid, name, desc, related, combinable)
    
    def _init_puzzles(self):
        puzzles_list = [
            ("desk_password", "书桌密码锁", "number", 1, "047", 
             ["注意数字的顺序...", "画中有什么数字？", "4、7、0 三个数字的组合"], ["painting_hint"]),
            ("anagram_puzzle", "字母重组谜题", "word", 2, "REMEMBER",
             ["这是一个变位词游戏...", "R-E-B-L-A-M-E-R 能组成什么词？", "想想与记忆相关的词..."], ["anagram_letters"]),
            ("map_box", "地图盒子", "word", 2, "LUSHAN",
             ["地图上标记了什么地方？", "北纬29°，东经116°是哪里？", "庐山的英文拼写..."], ["map_hint"]),
            ("safe_password", "保险箱密码", "number", 3, "0991",
             ["文件上说的'年份倒转'是什么意思？", "1990倒过来是什么？", "把数字反转..."], ["year_hint"]),
            ("clock_puzzle", "时钟机关", "number", 2, "0315",
             ["时钟上的时间有什么含义？", "时针和分针指向哪里？", "3点15分..."], ["clock_hand"]),
            ("color_puzzle", "符文顺序", "sequence", 3, ["red", "blue", "green"],
             ["符文的颜色有什么规律？", "彩虹的顺序...", "红-蓝-绿"], ["color_runes"]),
            ("music_box", "八音盒密码", "melody", 2, "1351",
             ["听八音盒的旋律...", "音符的顺序...", "哆-咪-索-哆"], ["music_box_key"]),
            ("hidden_text", "隐藏文字", "discovery", 1, "truth",
             ["用放大镜仔细查看...", "文字之间有什么？", "真相就在眼前"], ["magnifying_glass"]),
            ("tiny_writing", "微型文字", "discovery", 2, "guardian",
             ["需要放大才能看清...", "角落的文字...", "守护者"], ["magnifying_glass"]),
            ("riddle_door", "谜语之门", "riddle", 3, "silence",
             ["什么东西一说出来就打破了？", "沉默...", "SILENCE"], []),
            ("math_sequence", "数列谜题", "math", 2, "34",
             ["斐波那契数列...", "1,1,2,3,5,8,13,21,?", "下一个数是..."], []),
            ("mirror_puzzle", "镜像文字", "mirror", 2, "ESREVER",
             ["镜子里的文字是反的...", "REVERSE的镜像...", "反过来写"], ["mirror_shard"]),
            ("coin_puzzle", "金币机关", "balance", 2, "balance",
             ["金币两面的图案代表什么？", "眼睛代表观察，书籍代表知识...", "平衡两者"], ["mysterious_coin"]),
            ("final_puzzle", "最终试炼", "combination", 5, "knowledge",
             ["所有的线索汇聚在一起...", "你学到了什么？", "KNOWLEDGE"], []),
            ("bonus_puzzle", "隐藏挑战", "logic", 4, "42",
             ["生命、宇宙以及一切的答案...", "道格拉斯·亚当斯...", "42"], []),
        ]
        
        for pid, name, ptype, diff, answer, hints, required in puzzles_list:
            self.puzzles[pid] = Puzzle(pid, name, ptype, diff, answer, hints, required)
    
    def _init_achievements(self):
        achievements_list = [
            ("first_step", "初入迷途", "开始游戏，迈出第一步", "🚶"),
            ("truth_seeker", "真相探索者", "解锁真相主线", "🔍"),
            ("adventurer_spirit", "冒险精神", "解锁冒险主线", "⚔️"),
            ("detective_mind", "侦探思维", "解锁悬疑主线", "🔎"),
            ("puzzle_master", "解谜大师", "解开所有谜题", "🧩"),
            ("clue_collector", "线索收集者", "收集所有线索", "📜"),
            ("ending_collector", "结局收藏家", "解锁所有结局", "🎭"),
            ("speed_runner", "极速通关", "快速通关游戏", "⚡"),
            ("no_hint_challenge", "无提示挑战", "不使用任何提示通关", "🏅"),
            ("secret_finder", "秘密发现者", "发现隐藏剧情", "🔮"),
            ("combo_master", "组合大师", "成功组合所有可组合线索", "🔗"),
            ("perfect_choice", "完美选择", "在关键决策中做出正确选择", "✨"),
            ("time_traveler", "时间旅行者", "解锁时间线相关结局", "⏰"),
            ("truth_revealer", "真相揭露者", "达成真结局", "👑"),
            ("loyal_friend", "忠诚伙伴", "在关键时刻选择信任", "🤝"),
        ]
        
        for aid, name, desc, icon in achievements_list:
            self.achievements[aid] = Achievement(aid, name, desc, icon)
    
    def _init_clue_combinations(self):
        self.clue_combinations = {
            ("anagram_letters", "mirror_shard"): {
                "result": "mirrored_message",
                "name": "镜像信息",
                "description": "通过镜子看到的字母组成了隐藏的消息：'过去即未来'",
            },
            ("mysterious_coin", "secret_document"): {
                "result": "guardian_mark",
                "name": "守护者印记",
                "description": "金币上的符文与密令上的印记相匹配，揭示了守护者的真实身份",
            },
            ("mirror_shard", "clock_hand", "color_runes"): {
                "result": "final_key",
                "name": "最终之钥",
                "description": "三件神器组合成一把可以打开最终之门的钥匙",
            }
        }
    
    def _init_ending_requirements(self):
        self.ending_requirements = {
            Ending.TRUE_KNOWLEDGE_GUARDIAN: {
                "branch": StoryLine.TRUTH,
                "puzzles_solved": 12,
                "clues_collected": 10,
                "choices": ["trust_leader", "seek_truth"]
            },
            Ending.ADVENTURER: {
                "branch": StoryLine.ADVENTURE,
                "puzzles_solved": 8,
                "choices": ["take_treasure", "follow_map"]
            },
            Ending.MASTER_DETECTIVE: {
                "branch": StoryLine.MYSTERY,
                "puzzles_solved": 10,
                "choices": ["uncover_conspiracy", "expose_truth"]
            },
            Ending.SCHOLAR: {
                "puzzles_solved": 15,
                "clues_collected": 15,
            },
            Ending.BETRAYAL: {
                "branch": StoryLine.TRUTH,
                "choices": ["betray_leader", "take_power"]
            },
            Ending.SACRIFICE: {
                "branch": StoryLine.TRUTH,
                "choices": ["sacrifice_self", "save_others"]
            },
            Ending.TIMELESS: {
                "puzzles_solved": 12,
                "clues_collected": 12,
                "choices": ["accept_eternity"]
            },
            Ending.REVELATION: {
                "puzzles_solved": 15,
                "clues_collected": 15,
                "choices": ["reveal_all"]
            }
        }
    
    def _init_story_nodes(self):
        self.story_nodes = {
            "start": StoryNode(
                "start",
                "你在一个陌生的房间中醒来，四周一片昏暗。空气中弥漫着陈旧的灰尘味道。头痛欲裂，你试图回忆发生了什么，但记忆一片空白。\n\n你注意到：\n- 墙上挂着一幅奇怪的画\n- 角落有一张古老的书桌\n- 一扇紧锁的门挡住了去路\n- 地板上似乎有什么东西在发光",
                [
                    {"text": "查看墙上的画", "next_node": "look_at_painting"},
                    {"text": "检查古老的书桌", "next_node": "check_desk"},
                    {"text": "尝试打开门", "next_node": "try_door"},
                    {"text": "查看地板上发光的东西", "next_node": "check_floor_item"},
                ],
                tag="第一章：苏醒"
            ),
            
            "look_at_painting": StoryNode(
                "look_at_painting",
                "你走近那幅画。画中描绘的是一个古老的图书馆，但有些地方似乎不太对劲。画中的人物似乎在注视着你...\n\n在画框的角落，你发现了刻着的数字：4、7、0。",
                [
                    {"text": "仔细观察画中的人物", "next_node": "painting_figure_observed", "hidden": True},
                    {"text": "回到房间中央", "next_node": "start"},
                ],
                clue={
                    "id": "painting_hint",
                    "name": "画中的数字",
                    "description": "画框角落刻着奇怪的数字：4、7、0"
                },
                tag="第一章：苏醒"
            ),
            
            "painting_figure_observed": StoryNode(
                "painting_figure_observed",
                "当你凝视画中人物的眼睛时，你感到一阵眩晕。画中的图书馆似乎变得真实起来，你能闻到旧书的味道，听到书页翻动的声音...\n\n这是一个重要的发现——这幅画可能不仅仅是一幅画。",
                [
                    {"text": "回到房间中央", "next_node": "start"},
                ],
                tag="隐藏：画中世界"
            ),
            
            "check_floor_item": StoryNode(
                "check_floor_item",
                "你走到发光的物体前，发现是一枚神秘的金币。一面刻着一只眼睛，另一面刻着一本打开的书。\n\n当你拿起金币时，你听到轻微的'咔哒'声，书桌的一个小抽屉弹开了一条缝。",
                [
                    {"text": "检查弹开的抽屉", "next_node": "secret_drawer"},
                    {"text": "回到房间中央", "next_node": "start"},
                ],
                clue={
                    "id": "mysterious_coin",
                    "name": "神秘金币",
                    "description": "一面刻着眼睛，一面刻着书籍"
                },
                tag="第一章：苏醒"
            ),
            
            "secret_drawer": StoryNode(
                "secret_drawer",
                "抽屉里有一面破碎的小镜子。当你拿起它时，你看到镜中映照出的不是你自己的脸，而是一个穿着古老服饰的陌生人...\n\n镜中的人似乎在说些什么，但你听不清楚。",
                [
                    {"text": "回到房间中央", "next_node": "start"},
                ],
                clue={
                    "id": "mirror_shard",
                    "name": "镜子碎片",
                    "description": "映照出不是你自己的倒影"
                },
                tag="隐藏：镜中之人"
            ),
            
            "check_desk": StoryNode(
                "check_desk",
                "你走到书桌前。这张书桌看起来有数百年的历史，上面雕刻着复杂的花纹。\n\n书桌上有：\n- 一个上锁的抽屉（三位数密码锁）\n- 一本摊开的日记本\n- 一盏熄灭的油灯",
                [
                    {"text": "尝试打开密码锁", "next_node": "puzzle_desk_lock"},
                    {"text": "阅读日记本", "next_node": "read_diary"},
                    {"text": "检查油灯", "next_node": "check_lamp"},
                    {"text": "回到房间中央", "next_node": "start"},
                ],
                tag="第一章：苏醒"
            ),
            
            "read_diary": StoryNode(
                "read_diary",
                "日记本的主人自称是'知识守护者'。日记的内容令人不安：\n\n'第47天...他们开始怀疑我了。我知道的太多了...'\n'真相就藏在书里。REMEMBER...'\n'如果有人发现这本日记，请记住：不要相信表面看到的一切。守护者中出了叛徒...'\n\n日记到这里就断了。",
                [
                    {"text": "继续探索书桌", "next_node": "check_desk"},
                ],
                clue={
                    "id": "old_diary",
                    "name": "破旧日记",
                    "description": "前任守护者的日记，充满悲伤的故事"
                },
                tag="第一章：苏醒"
            ),
            
            "check_lamp": StoryNode(
                "check_lamp",
                "油灯已经熄灭很久了。但你注意到灯座上刻着一些小字。\n\n凑近一看，上面写着：'当三钟合一，真相将显现。3:15是关键。'\n\n灯座旁边有一个空槽，似乎缺少什么东西。",
                [
                    {"text": "继续探索书桌", "next_node": "check_desk"},
                ],
                clue={
                    "id": "clock_hand",
                    "name": "遗失的时针",
                    "description": "古老时钟的时针，指向某个特定时间"
                },
                tag="隐藏：时间之谜"
            ),
            
            "puzzle_desk_lock": StoryNode(
                "puzzle_desk_lock",
                "抽屉的密码锁需要输入三位数。锁上刻着一行小字：'画中藏真理，顺序在人心。'\n\n你收集到的线索可能会有帮助。",
                [
                    {"text": "输入密码", "next_node": "check_desk_puzzle"},
                    {"text": "需要提示", "next_node": "desk_hint_1"},
                    {"text": "返回", "next_node": "check_desk"},
                ],
                puzzle={
                    "id": "desk_password",
                    "type": "number",
                    "name": "书桌密码锁"
                },
                tag="谜题1：数字密码"
            ),
            
            "desk_hint_1": StoryNode(
                "desk_hint_1",
                "【提示等级1】\n\n想想你在画中看到的数字...\n\n4、7、0 这三个数字如何排列？",
                [
                    {"text": "再给我一点提示", "next_node": "desk_hint_2"},
                    {"text": "我明白了，输入密码", "next_node": "check_desk_puzzle"},
                    {"text": "返回", "next_node": "puzzle_desk_lock"},
                ],
                tag="提示"
            ),
            
            "desk_hint_2": StoryNode(
                "desk_hint_2",
                "【提示等级2】\n\n画中的数字顺序...0在最前面，然后是4，最后是7？\n\n不对，等一下...也许应该反过来？0-4-7？\n\n或者是0、4、7的某种组合...",
                [
                    {"text": "直接告诉我答案", "next_node": "desk_hint_3"},
                    {"text": "我自己想", "next_node": "check_desk_puzzle"},
                    {"text": "返回", "next_node": "puzzle_desk_lock"},
                ],
                tag="提示"
            ),
            
            "desk_hint_3": StoryNode(
                "desk_hint_3",
                "【提示等级3 - 答案】\n\n密码是：0 4 7\n\n即输入 047\n\n（画中的数字是4、7、0，但需要按0、4、7的顺序排列）",
                [
                    {"text": "输入密码", "next_node": "check_desk_puzzle"},
                    {"text": "返回", "next_node": "puzzle_desk_lock"},
                ],
                tag="提示"
            ),
            
            "desk_unlocked": StoryNode(
                "desk_unlocked",
                "【解锁成功！】\n\n'咔哒'一声，抽屉打开了。\n\n里面有：\n- 一把生锈的铜钥匙\n- 一张写着字母的纸条：R-E-B-L-A-M-E-R\n- 一张便签：'书架第3层的秘密等待着你'\n\n字母R-E-B-L-A-M-E-R...似乎可以组成什么词？",
                [
                    {"text": "研究字母谜题", "next_node": "ponder_anagram"},
                    {"text": "回到房间中央", "next_node": "start"},
                ],
                clue={
                    "id": "rusty_key",
                    "name": "生锈的铜钥匙",
                    "description": "一把古老的钥匙，上面刻着奇怪的符文"
                },
                tag="第一章：苏醒"
            ),
            
            "ponder_anagram": StoryNode(
                "ponder_anagram",
                "R-E-B-L-A-M-E-R\n\n你反复默念这些字母...\n\nR...E...M...E...M...B...E...R？\n\n不对，等一下...\n\nR-E-M-E-M-B-E-R？\n\n哦！等一下，给的字母是R-E-B-L-A-M-E-R...\n\n让我重新排列：R E M E M B E R？不对，没有M...\n\n等等，原字母是R、E、B、L、A、M、E、R\n\nR E M E M B E R？不，应该是...\n\nREMEMBER！对！就是这个词！\n\nR-E-M-E-M-B-E-R",
                [
                    {"text": "我想我知道答案了", "next_node": "anagram_solution_idea"},
                    {"text": "先回到房间", "next_node": "start"},
                ],
                clue={
                    "id": "anagram_letters",
                    "name": "字母碎片",
                    "description": "散落的字母卡片：R、E、B、L、A、M、E、R"
                },
                tag="线索：字母谜题"
            ),
            
            "anagram_solution_idea": StoryNode(
                "anagram_solution_idea",
                "你更加确信答案是 REMEMBER。\n\n这个词在日记本中也出现过——'真相就藏在书里。REMEMBER...'\n\n这一定不是巧合。你需要找到使用这个答案的地方。",
                [
                    {"text": "回到房间中央", "next_node": "start"},
                ],
                tag="推理"
            ),
            
            "try_door": StoryNode(
                "try_door",
                "你走到门前，发现门锁着。门把手旁边有一个钥匙孔，看起来正好可以插入一把钥匙。\n\n门上刻着一行字：'唯有真正的探索者方能通过。'",
                [
                    {"text": "使用钥匙开门", "next_node": "use_key_on_door"},
                    {"text": "仔细研究门上的刻字", "next_node": "study_door_inscription"},
                    {"text": "回到房间中央", "next_node": "start"},
                ],
                tag="第一章：苏醒"
            ),
            
            "study_door_inscription": StoryNode(
                "study_door_inscription",
                "你仔细研究门上的刻字。'唯有真正的探索者方能通过。'\n\n这句话似乎另有深意。什么是'真正的探索者'？\n\n当你用手指轻轻抚摸刻痕时，你感觉到有些刻痕比其他的更深...\n\n也许这是一个暗示？",
                [
                    {"text": "回到房间中央", "next_node": "start"},
                ],
                tag="隐藏：门的秘密"
            ),
            
            "use_key_on_door": StoryNode(
                "use_key_on_door",
                "你检查自己的物品...",
                [
                    
                ],
                check_clue={
                    "clue_id": "rusty_key",
                    "success_node": "door_opened_cinematic",
                    "fail_node": "no_key_yet"
                },
                tag="第一章：苏醒"
            ),
            
            "no_key_yet": StoryNode(
                "no_key_yet",
                "你还没有找到钥匙。继续探索房间吧。\n\n也许书桌的抽屉里有什么？",
                [
                    {"text": "回到房间中央", "next_node": "start"},
                ],
                tag="第一章：苏醒"
            ),
            
            "door_opened_cinematic": StoryNode(
                "door_opened_cinematic",
                "【剧情动画】\n\n你将生锈的铜钥匙插入锁孔...\n\n'咔哒——'\n\n锁开了。但门没有立即打开。相反，你听到墙壁后面传来齿轮转动的声音。\n\n'咯吱——咯吱——'\n\n整个门墙开始向侧面移动，露出一条隐藏的走廊！\n\n这不仅仅是一扇门——这是一个机关！",
                [
                    {"text": "进入隐藏走廊", "next_node": "hidden_corridor"},
                ],
                tag="第二章：真相之路"
            ),
            
            "hidden_corridor": StoryNode(
                "hidden_corridor",
                "你走进隐藏的走廊。墙上挂着几盏油灯，发出微弱的光芒。墙壁上绘着古老的壁画，描绘着一些穿着长袍的人在进行某种仪式。\n\n走廊有三个岔路：\n- 左边的路传来轻微的水流声\n- 中间的路有微弱的光芒\n- 右边的路传来低沉的嗡嗡声",
                [
                    {"text": "走左边的路（水声）", "next_node": "water_path", "story_branch": StoryLine.ADVENTURE},
                    {"text": "走中间的路（光芒）", "next_node": "light_path", "story_branch": StoryLine.TRUTH},
                    {"text": "走右边的路（嗡嗡声）", "next_node": "mystery_path", "story_branch": StoryLine.MYSTERY},
                ],
                tag="关键选择：分岔路口"
            ),
            
            "water_path": StoryNode(
                "water_path",
                "【冒险主线开启】\n\n你选择了左边的路。水声越来越响，很快你来到了一个巨大的地下洞穴。\n\n洞穴中央是一片发光的地下湖，湖中央有一座小岛，岛上有一个发光的宝箱。\n\n湖面上有一些摇晃的木板，看起来可以当作桥。但木板很不稳固，而且湖水看起来深不见底。",
                [
                    {"text": "小心翼翼地走木板", "next_node": "cross_lake_careful"},
                    {"text": "寻找其他方法", "next_node": "search_lake_shore"},
                ],
                story_branch=StoryLine.ADVENTURE,
                tag="冒险主线：地下湖"
            ),
            
            "light_path": StoryNode(
                "light_path",
                "【真相主线开启】\n\n你选择了中间的路。光芒越来越亮，很快你来到了一个宏伟的大厅。\n\n大厅中央有一个巨大的光球，散发着温暖的光芒。光球周围站着几个穿着长袍的人影——但当你走近时，他们消失了，只留下回声。\n\n'欢迎，探索者。你选择了真相之路。但真相往往伴随着代价...'\n\n光球中浮现出三个选项：",
                [
                    {"text": "我寻求知识", "next_node": "seek_knowledge"},
                    {"text": "我寻求力量", "next_node": "seek_power"},
                    {"text": "我寻求救赎", "next_node": "seek_redemption"},
                ],
                story_branch=StoryLine.TRUTH,
                tag="真相主线：光之大厅"
            ),
            
            "mystery_path": StoryNode(
                "mystery_path",
                "【悬疑主线开启】\n\n你选择了右边的路。嗡嗡声越来越响，很快你来到了一个布满监视器和屏幕的房间。\n\n屏幕上显示着各种画面——你之前走过的房间、走廊，甚至还有你自己。\n\n有人一直在监视你。\n\n'看来我们的客人终于醒了，'一个机械声音响起，'让我看看你有多聪明...'\n\n房间的门突然锁上了。墙上出现了一个巨大的拼图。",
                [
                    {"text": "接受挑战", "next_node": "accept_challenge"},
                    {"text": "寻找监视者", "next_node": "search_for_watcher"},
                ],
                story_branch=StoryLine.MYSTERY,
                tag="悬疑主线：监视之屋"
            ),
            
            "cross_lake_careful": StoryNode(
                "cross_lake_careful",
                "你深吸一口气，踏上第一块木板。\n\n'咯吱——'\n\n木板摇晃了一下，但稳住了。\n\n你一步一步，小心翼翼地向前走。木板在你脚下发出不祥的声音，但你保持平衡。\n\n终于，你到达了小岛！",
                [
                    {"text": "打开发光的宝箱", "next_node": "open_glowing_chest"},
                ],
                story_branch=StoryLine.ADVENTURE,
                tag="冒险主线：到达小岛"
            ),
            
            "search_lake_shore": StoryNode(
                "search_lake_shore",
                "你仔细搜索湖岸，发现了一些有趣的东西：\n\n- 一个隐藏的开关，可能会控制什么\n- 一条用石头标记的小路，通向湖的另一边\n- 墙上有一些奇怪的符号，看起来像是一道谜题",
                [
                    {"text": "尝试隐藏开关", "next_node": "try_hidden_switch"},
                    {"text": "走石头小路", "next_node": "stone_path"},
                    {"text": "研究墙上的符号", "next_node": "study_wall_symbols"},
                ],
                story_branch=StoryLine.ADVENTURE,
                tag="冒险主线：湖岸探索"
            ),
            
            "open_glowing_chest": StoryNode(
                "open_glowing_chest",
                "你打开宝箱，里面发出耀眼的光芒！\n\n宝箱中是：\n- 一张古老的藏宝图\n- 一个指南针\n- 一封信\n\n你打开信：\n\n'恭喜，勇敢的冒险者。你已经证明了自己的勇气。但真正的冒险才刚刚开始。藏宝图会指引你找到传说中的知识守护者宝藏。但要小心——宝藏往往伴随着诅咒...'\n\n藏宝图上标记着一条通往深处的路线。",
                [
                    {"text": "按照藏宝图前进", "next_node": "follow_treasure_map"},
                    {"text": "先返回岔路口", "next_node": "return_to_crossroads"},
                ],
                story_branch=StoryLine.ADVENTURE,
                tag="冒险主线：获得宝藏"
            ),
            
            "follow_treasure_map": StoryNode(
                "follow_treasure_map",
                "你按照藏宝图的指引，穿过一个又一个洞穴。路上你遇到了一些简单的机关陷阱，但都顺利化解了。\n\n终于，你来到了一扇巨大的石门前。门上刻着需要解开的谜题。",
                [
                    {"text": "解开石门谜题", "next_node": "stone_door_puzzle"},
                ],
                story_branch=StoryLine.ADVENTURE,
                tag="冒险主线：石门谜题"
            ),
            
            "stone_door_puzzle": StoryNode(
                "stone_door_puzzle",
                "石门上刻着一个数列谜题：\n\n1, 1, 2, 3, 5, 8, 13, 21, ?\n\n'下一个数字是什么？输入答案以开启大门。'",
                [
                    {"text": "输入答案", "next_node": "check_math_puzzle"},
                    {"text": "需要提示", "next_node": "math_hint_1"},
                ],
                puzzle={
                    "id": "math_sequence",
                    "type": "number",
                    "name": "数列谜题"
                },
                story_branch=StoryLine.ADVENTURE,
                tag="谜题11：数列谜题"
            ),
            
            "math_hint_1": StoryNode(
                "math_hint_1",
                "【提示等级1】\n\n这是一个著名的数列...\n\n每个数字是前两个数字之和。\n\n1 + 1 = 2\n1 + 2 = 3\n2 + 3 = 5\n...以此类推",
                [
                    {"text": "我明白了", "next_node": "check_math_puzzle"},
                    {"text": "再给一点提示", "next_node": "math_hint_2"},
                ],
                tag="提示"
            ),
            
            "math_hint_2": StoryNode(
                "math_hint_2",
                "【提示等级2】\n\n13 + 21 = ?\n\n答案是34。",
                [
                    {"text": "输入答案", "next_node": "check_math_puzzle"},
                ],
                tag="提示"
            ),
            
            "math_puzzle_solved": StoryNode(
                "math_puzzle_solved",
                "正确！石门缓缓打开。\n\n门后是一个巨大的宝藏室，堆满了金币、宝石和古老的文物。\n\n但在宝藏中央，有一个发光的祭坛，上面放着一本书——《知识守护者编年史》。\n\n你意识到，这些物质财富固然诱人，但真正的宝藏是这本书中蕴含的知识。",
                [
                    {"text": "拿走宝藏", "next_node": "take_treasure_ending"},
                    {"text": "选择知识之书", "next_node": "choose_book_ending"},
                ],
                story_branch=StoryLine.ADVENTURE,
                tag="冒险主线：最终选择"
            ),
            
            "take_treasure_ending": StoryNode(
                "take_treasure_ending",
                "【结局：冒险者】\n\n你选择了财富。你装满了几袋金币，带着藏宝图离开了这个地方。\n\n多年后，你成为了一个著名的冒险家，探索了无数古迹，积累了巨额财富。\n\n但偶尔在深夜，你会想起那个知识守护者的图书馆，想起那本你没有选择的书。\n\n你不禁好奇：如果当初选择了另一条路，会发生什么？\n\n【冒险主线结束】\n\n达成结局：冒险者",
                [
                    {"text": "查看成就", "next_node": "show_achievements"},
                    {"text": "重新开始", "next_node": "restart_game"},
                    {"text": "返回主菜单", "next_node": "main_menu"},
                ],
                is_ending=True,
                tag="结局：冒险者"
            ),
            
            "choose_book_ending": StoryNode(
                "choose_book_ending",
                "【结局：学者】\n\n你选择了知识。你拿起那本《知识守护者编年史》，开始阅读。\n\n书中记载着失落文明的智慧、古老的魔法、以及宇宙的真相。\n\n你花了数年时间研究这些知识，最终成为了一名伟大的学者。\n\n虽然你没有物质财富，但你拥有的知识是无价的。\n\n【隐藏结局解锁】\n\n达成结局：学者",
                [
                    {"text": "查看成就", "next_node": "show_achievements"},
                    {"text": "重新开始", "next_node": "restart_game"},
                    {"text": "返回主菜单", "next_node": "main_menu"},
                ],
                is_ending=True,
                tag="结局：学者"
            ),
            
            "seek_knowledge": StoryNode(
                "seek_knowledge",
                "光球的光芒变得更加温暖。\n\n'知识是一条漫长而曲折的道路，探索者。你准备好了吗？'\n\n光球中浮现出更多选项：",
                [
                    {"text": "我已准备好学习", "next_node": "ready_to_learn"},
                    {"text": "先问几个问题", "next_node": "ask_questions"},
                ],
                story_branch=StoryLine.TRUTH,
                tag="真相主线：知识之路"
            ),
            
            "seek_power": StoryNode(
                "seek_power",
                "光球的光芒闪烁了一下，变得有些冰冷。\n\n'力量...这是一个危险的愿望。你确定吗？力量往往伴随着代价。'\n\n光球中浮现出警告：",
                [
                    {"text": "我愿意付出代价", "next_node": "power_cost"},
                    {"text": "改变主意", "next_node": "light_path"},
                ],
                story_branch=StoryLine.TRUTH,
                tag="真相主线：力量之路"
            ),
            
            "seek_redemption": StoryNode(
                "seek_redemption",
                "光球的光芒变得柔和而怜悯。\n\n'救赎...每个人都值得第二次机会。但救赎的道路往往是最艰难的。你愿意牺牲自己来拯救他人吗？'",
                [
                    {"text": "我愿意牺牲", "next_node": "sacrifice_path"},
                    {"text": "我需要思考", "next_node": "light_path"},
                ],
                story_branch=StoryLine.TRUTH,
                tag="真相主线：救赎之路"
            ),
            
            "ready_to_learn": StoryNode(
                "ready_to_learn",
                "很好。那么，让我给你上第一课。\n\n光球中浮现出三个神秘的符文，它们开始旋转、变化。\n\n'看看这些符文。它们代表着什么？\n\n红——热情与力量\n蓝——智慧与冷静\n绿——生命与自然\n\n但正确的顺序是什么？'",
                [
                    {"text": "尝试破解符文谜题", "next_node": "color_puzzle_challenge"},
                ],
                story_branch=StoryLine.TRUTH,
                tag="谜题6：符文顺序"
            ),
            
            "color_puzzle_challenge": StoryNode(
                "color_puzzle_challenge",
                "墙上出现了三个凹槽，分别可以放入红、蓝、绿三种符文。\n\n'按照正确的顺序排列它们...想想彩虹的顺序...'",
                [
                    {"text": "输入符文顺序", "next_node": "check_color_puzzle"},
                    {"text": "需要提示", "next_node": "color_hint_1"},
                ],
                puzzle={
                    "id": "color_puzzle",
                    "type": "sequence",
                    "name": "符文顺序"
                },
                story_branch=StoryLine.TRUTH,
                tag="谜题6：符文顺序"
            ),
            
            "color_hint_1": StoryNode(
                "color_hint_1",
                "【提示等级1】\n\n彩虹的颜色顺序...红、橙、黄、绿、蓝、靛、紫...\n\n但这里只有红、蓝、绿...",
                [
                    {"text": "再给一点提示", "next_node": "color_hint_2"},
                    {"text": "我想我知道了", "next_node": "check_color_puzzle"},
                ],
                tag="提示"
            ),
            
            "color_hint_2": StoryNode(
                "color_hint_2",
                "【提示等级2】\n\n红色代表热情，是一切的开始。\n蓝色代表智慧，指引方向。\n绿色代表生命，是最终的目的。\n\n所以顺序是：红-蓝-绿",
                [
                    {"text": "输入答案", "next_node": "check_color_puzzle"},
                ],
                tag="提示"
            ),
            
            "color_puzzle_solved": StoryNode(
                "color_puzzle_solved",
                "符文发出耀眼的光芒！\n\n'正确。你已经学会了第一课——正确的价值观顺序。\n\n现在，让我告诉你真相。\n\n你不是偶然来到这里的。你是被选中的。知识守护者组织正在衰落，我们需要新的守护者。\n\n你已经证明了自己的智慧。但还有最后一个考验...'",
                [
                    {"text": "接受最终考验", "next_node": "final_truth_test"},
                    {"text": "询问更多信息", "next_node": "more_info_about_truth"},
                ],
                story_branch=StoryLine.TRUTH,
                tag="真相主线：真相"
            ),
            
            "final_truth_test": StoryNode(
                "final_truth_test",
                "光球中浮现出最后的谜题：\n\n'什么是知识守护者最重要的品质？\n\n是勇气？是智慧？还是...'\n\n墙上出现了一个单词输入框。",
                [
                    {"text": "输入答案", "next_node": "check_final_puzzle"},
                    {"text": "需要提示", "next_node": "final_hint_1"},
                ],
                puzzle={
                    "id": "final_puzzle",
                    "type": "word",
                    "name": "最终试炼"
                },
                story_branch=StoryLine.TRUTH,
                tag="谜题14：最终试炼"
            ),
            
            "final_hint_1": StoryNode(
                "final_hint_1",
                "【提示等级1】\n\n回想你收集的所有线索...\n\n字母谜题的答案是 REMEMBER\n\n日记本里写着 REMEMBER\n\n你在整个冒险中学到了什么？",
                [
                    {"text": "再给一点提示", "next_node": "final_hint_2"},
                    {"text": "我想我知道了", "next_node": "check_final_puzzle"},
                ],
                tag="提示"
            ),
            
            "final_hint_2": StoryNode(
                "final_hint_2",
                "【提示等级2】\n\n知识守护者最重要的品质是...\n\nK-N-O-W-L-E-D-G-E\n\n知识本身。",
                [
                    {"text": "输入答案", "next_node": "check_final_puzzle"},
                ],
                tag="提示"
            ),
            
            "true_guardian_ending": StoryNode(
                "true_guardian_ending",
                "【真结局：真正的知识守护者】\n\n光球爆发出耀眼的光芒，整个大厅都被照亮了。\n\n'恭喜你，探索者。你已经证明了自己有资格成为新一代的知识守护者。\n\n知识不是力量，不是工具，而是一种责任。去守护那些被遗忘的智慧，去传播真理的光芒。'\n\n你感觉到一股力量涌入体内。你知道，你的人生将从此不同。\n\n你走出大厅，发现自己站在一片广阔的草原上。朝阳正在升起，新的一天开始了。\n\n【真结局达成】\n\n达成结局：真正的知识守护者",
                [
                    {"text": "查看成就", "next_node": "show_achievements"},
                    {"text": "重新开始", "next_node": "restart_game"},
                    {"text": "返回主菜单", "next_node": "main_menu"},
                ],
                is_ending=True,
                tag="真结局：真正的知识守护者"
            ),
            
            "power_cost": StoryNode(
                "power_cost",
                "光球闪烁着，似乎在评估你。\n\n'很好。如果你真的想要力量，那么就证明给我看。\n\n解决这个谜题，力量将是你的。但要记住——使用这股力量的责任也将是你的。'",
                [
                    {"text": "接受谜题", "next_node": "riddle_door_challenge"},
                ],
                story_branch=StoryLine.TRUTH,
                tag="真相主线：力量的代价"
            ),
            
            "riddle_door_challenge": StoryNode(
                "riddle_door_challenge",
                "墙上浮现出一个谜语：\n\n'什么东西你一说出来就打破了？'\n\nA) 沉默\nB) 玻璃\nC) 诺言\nD) 梦想",
                [
                    {"text": "选择答案", "next_node": "check_riddle_puzzle"},
                    {"text": "需要提示", "next_node": "riddle_hint_1"},
                ],
                puzzle={
                    "id": "riddle_door",
                    "type": "riddle",
                    "name": "谜语之门"
                },
                story_branch=StoryLine.TRUTH,
                tag="谜题10：谜语之门"
            ),
            
            "riddle_hint_1": StoryNode(
                "riddle_hint_1",
                "【提示等级1】\n\n想想每个选项...\n\n玻璃——可以被打破，但不需要说出来\n诺言——可以被打破，但不是一说出来就打破\n梦想——可以被打破，但同样不是一说出来就打破\n\n沉默——当你说出'沉默'这个词时，沉默就不存在了...",
                [
                    {"text": "我明白了", "next_node": "check_riddle_puzzle"},
                ],
                tag="提示"
            ),
            
            "riddle_puzzle_solved": StoryNode(
                "riddle_puzzle_solved",
                "你答对了！\n\n光球开始旋转，你感觉到一股强大的力量涌入体内。\n\n'力量...现在是你的了。但是记住——力量越大，责任越大。这股力量可以用来创造，也可以用来毁灭。选择在你。'\n\n你现在拥有了巨大的力量。但你的内心深处有一个疑问：\n\n我应该用这股力量做什么？",
                [
                    {"text": "用力量帮助他人", "next_node": "use_power_for_good"},
                    {"text": "用力量统治一切", "next_node": "use_power_for_evil"},
                ],
                story_branch=StoryLine.TRUTH,
                tag="真相主线：力量的选择"
            ),
            
            "use_power_for_good": StoryNode(
                "use_power_for_good",
                "【结局：牺牲】\n\n你选择用力量帮助他人。\n\n多年来，你用你的力量保护弱者、治愈伤痛、维护正义。\n\n但力量是有代价的。每次使用力量，你的生命就会缩短一些。\n\n终于，在一个风雨交加的夜晚，你为了拯救一个村庄免受洪水侵袭，用尽了最后的力量。\n\n你牺牲了自己，但你的传说将永远流传。\n\n达成结局：牺牲",
                [
                    {"text": "查看成就", "next_node": "show_achievements"},
                    {"text": "重新开始", "next_node": "restart_game"},
                    {"text": "返回主菜单", "next_node": "main_menu"},
                ],
                is_ending=True,
                tag="结局：牺牲"
            ),
            
            "use_power_for_evil": StoryNode(
                "use_power_for_evil",
                "【结局：背叛】\n\n你选择用力量统治一切。\n\n你建立了一个庞大的帝国，用力量镇压所有反对者。你成为了一个无情的统治者，被恐惧而非爱戴。\n\n但在内心深处，你感到空虚。权力没有给你带来幸福，只带来了孤独。\n\n一天，一个年轻的反叛者出现在你面前，像曾经的你一样。\n\n你意识到，你已经成为了自己曾经反对的那种人。\n\n达成结局：背叛",
                [
                    {"text": "查看成就", "next_node": "show_achievements"},
                    {"text": "重新开始", "next_node": "restart_game"},
                    {"text": "返回主菜单", "next_node": "main_menu"},
                ],
                is_ending=True,
                tag="结局：背叛"
            ),
            
            "sacrifice_path": StoryNode(
                "sacrifice_path",
                "光球变得温暖而神圣。\n\n'牺牲...这是最高尚的选择。但你真的准备好了吗？牺牲意味着放弃一切——你的生命、你的记忆、你的自我。'",
                [
                    {"text": "我已准备好牺牲", "next_node": "final_sacrifice"},
                    {"text": "改变主意", "next_node": "light_path"},
                ],
                story_branch=StoryLine.TRUTH,
                tag="真相主线：最终牺牲"
            ),
            
            "final_sacrifice": StoryNode(
                "final_sacrifice",
                "【结局：永恒】\n\n你做出了最终的选择——牺牲。\n\n光球拥抱了你，你感觉到自己的存在开始消散。但你并不感到恐惧，反而感到一种平静。\n\n'你的牺牲不会白费。你的精神将融入知识守护者的集体意识，永远守护着真理和智慧。'\n\n你消失了，但同时你无处不在。你成为了永恒的一部分。\n\n达成结局：永恒",
                [
                    {"text": "查看成就", "next_node": "show_achievements"},
                    {"text": "重新开始", "next_node": "restart_game"},
                    {"text": "返回主菜单", "next_node": "main_menu"},
                ],
                is_ending=True,
                tag="结局：永恒"
            ),
            
            "accept_challenge": StoryNode(
                "accept_challenge",
                "那个机械声音笑了起来。\n\n'很好！我喜欢有勇气的人。那么，让我们开始吧...'\n\n墙上的拼图开始活动，显示出第一个挑战：\n\n'镜像文字谜题：如果镜子里显示的是ESREVER，那么原文是什么？'",
                [
                    {"text": "尝试解答", "next_node": "mirror_puzzle_attempt"},
                ],
                story_branch=StoryLine.MYSTERY,
                tag="悬疑主线：挑战开始"
            ),
            
            "mirror_puzzle_attempt": StoryNode(
                "mirror_puzzle_attempt",
                "镜子里的文字是反的...\n\nESREVER\n\n反过来是什么？\n\nR-E-V-E-R-S-E\n\nREVERSE！",
                [
                    {"text": "输入答案", "next_node": "check_mirror_puzzle"},
                    {"text": "需要提示", "next_node": "mirror_hint_1"},
                ],
                puzzle={
                    "id": "mirror_puzzle",
                    "type": "mirror",
                    "name": "镜像文字"
                },
                story_branch=StoryLine.MYSTERY,
                tag="谜题12：镜像文字"
            ),
            
            "mirror_hint_1": StoryNode(
                "mirror_hint_1",
                "【提示等级1】\n\n镜子里的文字是左右翻转的。\n\n把ESREVER反过来写...\n\nR-E-V-E-R-S-E",
                [
                    {"text": "输入答案", "next_node": "check_mirror_puzzle"},
                ],
                tag="提示"
            ),
            
            "mirror_puzzle_solved": StoryNode(
                "mirror_puzzle_solved",
                "正确！机械声音听起来有些惊讶。\n\n'不错，不错。大多数人在这里就卡住了。让我们看看你能走多远...'\n\n墙上的拼图变化，显示出下一个挑战：\n\n'你有一枚金币，一面刻着眼睛，一面刻着书籍。这两个图案代表什么？它们之间的关系是什么？\n\n输入一个词来描述这种关系。'",
                [
                    {"text": "尝试解答", "next_node": "coin_puzzle_attempt"},
                ],
                story_branch=StoryLine.MYSTERY,
                tag="悬疑主线：下一个挑战"
            ),
            
            "coin_puzzle_attempt": StoryNode(
                "coin_puzzle_attempt",
                "眼睛代表观察、见证...\n书籍代表知识、学习...\n\n它们之间的关系是什么？\n\n观察带来知识？知识来自观察？\n\n还是说...平衡？\n\n是的，平衡！\n\n一个真正的知识守护者需要在观察（眼睛）和学习（书籍）之间取得平衡。",
                [
                    {"text": "输入答案", "next_node": "check_coin_puzzle"},
                    {"text": "需要提示", "next_node": "coin_hint_1"},
                ],
                puzzle={
                    "id": "coin_puzzle",
                    "type": "balance",
                    "name": "金币机关"
                },
                story_branch=StoryLine.MYSTERY,
                tag="谜题13：金币机关"
            ),
            
            "coin_hint_1": StoryNode(
                "coin_hint_1",
                "【提示等级1】\n\n眼睛和书籍...\n\n观察和知识...\n\n一个守护者需要同时拥有这两者，不能偏废。\n\n这种关系叫什么？\n\n平衡。",
                [
                    {"text": "输入答案", "next_node": "check_coin_puzzle"},
                ],
                tag="提示"
            ),
            
            "coin_puzzle_solved": StoryNode(
                "coin_puzzle_solved",
                "机械声音沉默了一会儿，然后缓缓说道：\n\n'...惊人。你是第一个解出这个谜题的人。'\n\n突然，房间里的监视器全部关闭了。一个隐藏的门打开了，露出一个人影。\n\n那是一个穿着破旧衣服的老人，看起来非常疲惫。\n\n'请...请帮帮我。我是被强迫做这些的。真正的阴谋比你想象的要深得多...'",
                [
                    {"text": "相信老人", "next_node": "trust_old_man"},
                    {"text": "保持警惕，询问更多", "next_node": "question_old_man"},
                ],
                story_branch=StoryLine.MYSTERY,
                tag="悬疑主线：真相大白"
            ),
            
            "trust_old_man": StoryNode(
                "trust_old_man",
                "老人感激地看着你。\n\n'谢谢你...我就知道你会相信我。让我告诉你真相...\n\n知识守护者组织内部出现了分裂。一部分人想要用知识保护世界，另一部分人想要用知识统治世界。\n\n我是属于前者的。但后者囚禁了我，强迫我设计这些试炼来筛选新的守护者...'\n\n老人突然剧烈咳嗽起来。\n\n'他们...在这栋建筑的深处安放了一个装置...可以抹除所有人的记忆...你必须...阻止他们...'",
                [
                    {"text": "我会阻止他们", "next_node": "stop_the_conspiracy"},
                    {"text": "先让我了解更多", "next_node": "learn_more_about_conspiracy"},
                ],
                story_branch=StoryLine.MYSTERY,
                tag="悬疑主线：阴谋"
            ),
            
            "question_old_man": StoryNode(
                "question_old_man",
                "你保持警惕，问道：'我怎么知道你不是在骗我？'\n\n老人苦笑了一下。\n\n'你不必相信我。但至少听听这个——如果你继续深入，你会发现真相。但要小心，不是所有的守护者都是好人。'\n\n老人递给你一张照片。\n\n照片上是一群穿着长袍的人，其中一个人的脸被划掉了。\n\n'找到这个人...他是关键。'",
                [
                    {"text": "接受照片，继续探索", "next_node": "continue_investigation"},
                    {"text": "拒绝，走自己的路", "next_node": "go_alone"},
                ],
                story_branch=StoryLine.MYSTERY,
                tag="悬疑主线：选择"
            ),
            
            "stop_the_conspiracy": StoryNode(
                "stop_the_conspiracy",
                "【结局：名侦探】\n\n你决定阻止这个阴谋。\n\n按照老人的指引，你找到了阴谋者的巢穴。经过一番智斗，你成功揭露了他们的计划，阻止了记忆抹除装置的启动。\n\n你成为了一个传奇——一个揭露了知识守护者内部阴谋的英雄。\n\n但你知道，这只是开始。还有更多的秘密等待被发现...\n\n达成结局：名侦探",
                [
                    {"text": "查看成就", "next_node": "show_achievements"},
                    {"text": "重新开始", "next_node": "restart_game"},
                    {"text": "返回主菜单", "next_node": "main_menu"},
                ],
                is_ending=True,
                tag="结局：名侦探"
            ),
            
            "reveal_all_ending": StoryNode(
                "reveal_all_ending",
                "【隐藏结局：启示】\n\n在揭露了阴谋之后，你发现了一个更深层的真相。\n\n知识守护者组织的存在本身就是一个更大的秘密。他们不是在守护知识——他们是在守护一个关于现实本质的秘密。\n\n你发现了真相，但真相让你质疑一切。\n\n达成结局：启示",
                [
                    {"text": "查看成就", "next_node": "show_achievements"},
                    {"text": "重新开始", "next_node": "restart_game"},
                    {"text": "返回主菜单", "next_node": "main_menu"},
                ],
                is_ending=True,
                tag="结局：启示"
            ),
            
            "show_achievements": StoryNode(
                "show_achievements",
                "【成就系统】\n\n这是一个特殊节点，用于显示玩家获得的成就。\n\n（实际游戏中会显示成就列表）",
                [
                    {"text": "继续", "next_node": "ending_screen"},
                ],
                tag="成就"
            ),
            
            "ending_screen": StoryNode(
                "ending_screen",
                "游戏结束。感谢你的游玩！\n\n你可以：\n- 重新开始，体验不同的剧情分支\n- 尝试解锁所有结局\n- 发现隐藏的秘密\n\n每一次选择都可能改变一切...",
                [
                    {"text": "重新开始", "next_node": "restart_game"},
                    {"text": "返回主菜单", "next_node": "main_menu"},
                ],
                tag="游戏结束"
            ),
            
            "main_menu": StoryNode(
                "main_menu",
                "【主菜单】",
                [
                    {"text": "开始新游戏", "next_node": "start"},
                    {"text": "读取存档", "next_node": "load_game_menu"},
                    {"text": "查看成就", "next_node": "achievements_menu"},
                ],
                tag="主菜单"
            ),
        }

class GameState:
    def __init__(self):
        self.current_node_id = "start"
        self.current_story_branch = None
        self.collected_clues = []
        self.clues_data = {}
        self.solved_puzzles = []
        self.unlocked_achievements = []
        self.unlocked_endings = []
        self.visited_nodes = []
        self.choices_made = []
        self.puzzle_hints_used = {}
        self.playthrough_start_time = None
        self.difficulty = Difficulty.NORMAL
        self.combined_clues = []
        self.auto_save_enabled = True

class SaveManager:
    SAVE_DIR = "saves"
    MAX_SAVES = 10
    
    def __init__(self):
        self._ensure_save_dir()
    
    def _ensure_save_dir(self):
        if not os.path.exists(self.SAVE_DIR):
            os.makedirs(self.SAVE_DIR)
    
    def list_saves(self) -> List[Dict]:
        saves = []
        if os.path.exists(self.SAVE_DIR):
            for filename in os.listdir(self.SAVE_DIR):
                if filename.endswith(".json"):
                    filepath = os.path.join(self.SAVE_DIR, filename)
                    try:
                        with open(filepath, "r", encoding="utf-8") as f:
                            data = json.load(f)
                            saves.append({
                                "slot": data.get("slot", 0),
                                "name": data.get("save_name", "存档"),
                                "node": data.get("current_node_id", "start"),
                                "timestamp": data.get("timestamp", ""),
                                "playtime": data.get("playtime", 0),
                                "branch": data.get("current_story_branch", ""),
                                "file": filepath
                            })
                    except:
                        continue
        return sorted(saves, key=lambda x: x["slot"])
    
    def save_game(self, state: GameState, slot: int = 0, save_name: str = None) -> bool:
        try:
            playtime = 0
            if state.playthrough_start_time:
                playtime = int((datetime.now() - state.playthrough_start_time).total_seconds())
            
            save_data = {
                "slot": slot,
                "save_name": save_name or f"存档 {slot+1}",
                "current_node_id": state.current_node_id,
                "current_story_branch": state.current_story_branch,
                "collected_clues": state.collected_clues,
                "solved_puzzles": state.solved_puzzles,
                "unlocked_achievements": state.unlocked_achievements,
                "unlocked_endings": state.unlocked_endings,
                "visited_nodes": state.visited_nodes,
                "choices_made": state.choices_made,
                "puzzle_hints_used": state.puzzle_hints_used,
                "difficulty": state.difficulty,
                "combined_clues": state.combined_clues,
                "timestamp": datetime.now().isoformat(),
                "playtime": playtime
            }
            
            filepath = os.path.join(self.SAVE_DIR, f"save_{slot}.json")
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
            
            return True
        except Exception as e:
            print(f"保存失败: {e}")
            return False
    
    def load_game(self, state: GameState, slot: int) -> bool:
        try:
            filepath = os.path.join(self.SAVE_DIR, f"save_{slot}.json")
            if not os.path.exists(filepath):
                return False
            
            with open(filepath, "r", encoding="utf-8") as f:
                save_data = json.load(f)
            
            state.current_node_id = save_data.get("current_node_id", "start")
            state.current_story_branch = save_data.get("current_story_branch")
            state.collected_clues = save_data.get("collected_clues", [])
            state.solved_puzzles = save_data.get("solved_puzzles", [])
            state.unlocked_achievements = save_data.get("unlocked_achievements", [])
            state.unlocked_endings = save_data.get("unlocked_endings", [])
            state.visited_nodes = save_data.get("visited_nodes", [])
            state.choices_made = save_data.get("choices_made", [])
            state.puzzle_hints_used = save_data.get("puzzle_hints_used", {})
            state.difficulty = save_data.get("difficulty", Difficulty.NORMAL)
            state.combined_clues = save_data.get("combined_clues", [])
            
            return True
        except Exception as e:
            print(f"读取失败: {e}")
            return False

class TextAdventureGame:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("知识守护者 - 文字冒险解谜游戏")
        self.root.geometry("1000x700")
        self.root.minsize(900, 600)
        
        self.game_data = GameData()
        self.state = GameState()
        self.save_manager = SaveManager()
        
        self._setup_styles()
        self._create_main_menu()
        
        self.state.playthrough_start_time = datetime.now()
    
    def _setup_styles(self):
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        self.colors = {
            "bg_main": "#1a1a2e",
            "bg_secondary": "#16213e",
            "bg_light": "#0f3460",
            "accent": "#e94560",
            "accent_light": "#ff6b6b",
            "text": "#eaeaea",
            "text_dim": "#888888",
            "success": "#4ade80",
            "warning": "#fbbf24",
            "clue": "#60a5fa",
            "puzzle": "#c084fc"
        }
        
        self.root.configure(bg=self.colors["bg_main"])
        
        self.style.configure("Title.TLabel", 
                            font=("Microsoft YaHei", 24, "bold"),
                            background=self.colors["bg_main"],
                            foreground=self.colors["accent"])
        
        self.style.configure("Subtitle.TLabel",
                            font=("Microsoft YaHei", 12),
                            background=self.colors["bg_main"],
                            foreground=self.colors["text"])
        
        self.style.configure("Story.TLabel",
                            font=("Microsoft YaHei", 11),
                            background=self.colors["bg_secondary"],
                            foreground=self.colors["text"])
        
        self.style.configure("Option.TButton",
                            font=("Microsoft YaHei", 11),
                            padding=10)
        
        self.style.map("Option.TButton",
                       background=[("active", self.colors["accent"])],
                       foreground=[("active", "#ffffff")])
    
    def _create_main_menu(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        
        main_frame = tk.Frame(self.root, bg=self.colors["bg_main"])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=50, pady=50)
        
        title_label = ttk.Label(main_frame, text="知识守护者", style="Title.TLabel")
        title_label.pack(pady=(0, 10))
        
        subtitle_label = ttk.Label(main_frame, text="—— 文字冒险解谜游戏 ——", style="Subtitle.TLabel")
        subtitle_label.pack(pady=(0, 50))
        
        buttons_frame = tk.Frame(main_frame, bg=self.colors["bg_main"])
        buttons_frame.pack()
        
        new_game_btn = self._create_menu_button(buttons_frame, "开始新游戏", self._start_new_game)
        new_game_btn.pack(pady=10)
        
        load_game_btn = self._create_menu_button(buttons_frame, "读取存档", self._show_load_menu)
        load_game_btn.pack(pady=10)
        
        achievements_btn = self._create_menu_button(buttons_frame, "成就系统", self._show_achievements_menu)
        achievements_btn.pack(pady=10)
        
        settings_btn = self._create_menu_button(buttons_frame, "游戏设置", self._show_settings_menu)
        settings_btn.pack(pady=10)
        
        quit_btn = self._create_menu_button(buttons_frame, "退出游戏", self.root.quit)
        quit_btn.pack(pady=10)
        
        version_label = tk.Label(main_frame, text="版本 2.0 | 沉浸式剧情互动平台",
                                  font=("Microsoft YaHei", 9),
                                  bg=self.colors["bg_main"],
                                  fg=self.colors["text_dim"])
        version_label.pack(side=tk.BOTTOM, pady=20)
    
    def _create_menu_button(self, parent, text, command):
        btn = tk.Button(parent, text=text,
                        font=("Microsoft YaHei", 14),
                        bg=self.colors["bg_light"],
                        fg=self.colors["text"],
                        activebackground=self.colors["accent"],
                        activeforeground="#ffffff",
                        width=20,
                        height=2,
                        relief=tk.FLAT,
                        cursor="hand2",
                        command=command)
        return btn
    
    def _start_new_game(self):
        self.state = GameState()
        self.state.playthrough_start_time = datetime.now()
        self._create_game_interface()
        self._display_node("start")
    
    def _create_game_interface(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        
        self.paned = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, bg=self.colors["bg_main"])
        self.paned.pack(fill=tk.BOTH, expand=True)
        
        left_frame = tk.Frame(self.paned, bg=self.colors["bg_secondary"], width=250)
        self.paned.add(left_frame, minsize=200)
        
        self._create_left_panel(left_frame)
        
        right_frame = tk.Frame(self.paned, bg=self.colors["bg_main"])
        self.paned.add(right_frame, minsize=600)
        
        self._create_right_panel(right_frame)
        
        self.paned.update()
        self.paned.sash_place(0, 250, 0)
    
    def _create_left_panel(self, parent):
        title_frame = tk.Frame(parent, bg=self.colors["bg_light"])
        title_frame.pack(fill=tk.X)
        
        tk.Label(title_frame, text="📜 线索收藏",
                 font=("Microsoft YaHei", 12, "bold"),
                 bg=self.colors["bg_light"],
                 fg=self.colors["clue"]).pack(pady=10)
        
        clues_container = tk.Frame(parent, bg=self.colors["bg_secondary"])
        clues_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.clues_listbox = tk.Listbox(clues_container,
                                         font=("Microsoft YaHei", 10),
                                         bg=self.colors["bg_light"],
                                         fg=self.colors["text"],
                                         selectbackground=self.colors["accent"],
                                         selectforeground="#ffffff",
                                         relief=tk.FLAT,
                                         height=10)
        self.clues_listbox.pack(fill=tk.BOTH, expand=True)
        self.clues_listbox.bind('<<ListboxSelect>>', self._on_clue_selected)
        
        clue_detail_frame = tk.LabelFrame(parent, text="线索详情",
                                           font=("Microsoft YaHei", 9, "bold"),
                                           bg=self.colors["bg_secondary"],
                                           fg=self.colors["text"],
                                           relief=tk.GROOVE)
        clue_detail_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.clue_detail_label = tk.Label(clue_detail_frame,
                                           text="选择线索查看详情",
                                           font=("Microsoft YaHei", 9),
                                           bg=self.colors["bg_secondary"],
                                           fg=self.colors["text_dim"],
                                           wraplength=200,
                                           justify=tk.LEFT)
        self.clue_detail_label.pack(padx=5, pady=5)
        
        combine_frame = tk.LabelFrame(parent, text="🔗 线索组合",
                                       font=("Microsoft YaHei", 9, "bold"),
                                       bg=self.colors["bg_secondary"],
                                       fg=self.colors["text"],
                                       relief=tk.GROOVE)
        combine_frame.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Button(combine_frame, text="尝试组合线索",
                  font=("Microsoft YaHei", 9),
                  bg=self.colors["bg_light"],
                  fg=self.colors["text"],
                  activebackground=self.colors["accent"],
                  activeforeground="#ffffff",
                  relief=tk.FLAT,
                  cursor="hand2",
                  command=self._show_combine_dialog).pack(pady=5, padx=5, fill=tk.X)
        
        progress_frame = tk.LabelFrame(parent, text="📊 游戏进度",
                                        font=("Microsoft YaHei", 9, "bold"),
                                        bg=self.colors["bg_secondary"],
                                        fg=self.colors["text"],
                                        relief=tk.GROOVE)
        progress_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.progress_labels = {}
        stats = [("线索", "collected_clues", self.colors["clue"]),
                 ("谜题", "solved_puzzles", self.colors["puzzle"]),
                 ("成就", "achievements", self.colors["success"])]
        
        for label_text, key, color in stats:
            frame = tk.Frame(progress_frame, bg=self.colors["bg_secondary"])
            frame.pack(fill=tk.X, padx=5, pady=2)
            
            tk.Label(frame, text=f"{label_text}:",
                     font=("Microsoft YaHei", 9),
                     bg=self.colors["bg_secondary"],
                     fg=self.colors["text"]).pack(side=tk.LEFT)
            
            self.progress_labels[key] = tk.Label(frame, text="0",
                                                   font=("Microsoft YaHei", 9, "bold"),
                                                   bg=self.colors["bg_secondary"],
                                                   fg=color)
            self.progress_labels[key].pack(side=tk.RIGHT)
        
        menu_buttons_frame = tk.Frame(parent, bg=self.colors["bg_secondary"])
        menu_buttons_frame.pack(fill=tk.X, padx=5, pady=10)
        
        tk.Button(menu_buttons_frame, text="💾 保存",
                  font=("Microsoft YaHei", 9),
                  bg=self.colors["bg_light"],
                  fg=self.colors["text"],
                  activebackground=self.colors["success"],
                  activeforeground="#ffffff",
                  relief=tk.FLAT,
                  cursor="hand2",
                  command=self._quick_save).pack(side=tk.LEFT, padx=2, fill=tk.X, expand=True)
        
        tk.Button(menu_buttons_frame, text="📂 读取",
                  font=("Microsoft YaHei", 9),
                  bg=self.colors["bg_light"],
                  fg=self.colors["text"],
                  activebackground=self.colors["accent_light"],
                  activeforeground="#ffffff",
                  relief=tk.FLAT,
                  cursor="hand2",
                  command=self._show_load_menu).pack(side=tk.LEFT, padx=2, fill=tk.X, expand=True)
        
        tk.Button(menu_buttons_frame, text="📖 回顾",
                  font=("Microsoft YaHei", 9),
                  bg=self.colors["bg_light"],
                  fg=self.colors["text"],
                  activebackground=self.colors["accent"],
                  activeforeground="#ffffff",
                  relief=tk.FLAT,
                  cursor="hand2",
                  command=self._show_story_recap).pack(side=tk.LEFT, padx=2, fill=tk.X, expand=True)
        
        tk.Button(menu_buttons_frame, text="⚙️",
                  font=("Microsoft YaHei", 9),
                  bg=self.colors["bg_light"],
                  fg=self.colors["text"],
                  activebackground=self.colors["accent"],
                  activeforeground="#ffffff",
                  relief=tk.FLAT,
                  cursor="hand2",
                  command=self._show_settings_menu).pack(side=tk.LEFT, padx=2)
    
    def _create_right_panel(self, parent):
        top_frame = tk.Frame(parent, bg=self.colors["bg_light"])
        top_frame.pack(fill=tk.X)
        
        self.node_tag_label = tk.Label(top_frame, text="",
                                        font=("Microsoft YaHei", 10, "bold"),
                                        bg=self.colors["bg_light"],
                                        fg=self.colors["accent"])
        self.node_tag_label.pack(side=tk.LEFT, padx=15, pady=10)
        
        self.playtime_label = tk.Label(top_frame, text="游戏时间: 0:00",
                                        font=("Microsoft YaHei", 9),
                                        bg=self.colors["bg_light"],
                                        fg=self.colors["text_dim"])
        self.playtime_label.pack(side=tk.RIGHT, padx=15, pady=10)
        
        story_frame = tk.LabelFrame(parent, text="剧情",
                                     font=("Microsoft YaHei", 11, "bold"),
                                     bg=self.colors["bg_secondary"],
                                     fg=self.colors["text"],
                                     relief=tk.GROOVE)
        story_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.text_scrollbar = ttk.Scrollbar(story_frame)
        self.text_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.text_area = tk.Text(story_frame,
                                  font=("Microsoft YaHei", 11),
                                  bg=self.colors["bg_secondary"],
                                  fg=self.colors["text"],
                                  insertbackground=self.colors["text"],
                                  selectbackground=self.colors["accent"],
                                  selectforeground="#ffffff",
                                  wrap=tk.WORD,
                                  state=tk.DISABLED,
                                  padx=20,
                                  pady=20,
                                  yscrollcommand=self.text_scrollbar.set,
                                  relief=tk.FLAT,
                                  cursor="arrow")
        self.text_area.pack(fill=tk.BOTH, expand=True)
        self.text_scrollbar.config(command=self.text_area.yview)
        
        self.text_area.tag_configure("character", foreground=self.colors["accent"], font=("Microsoft YaHei", 11, "bold"))
        self.text_area.tag_configure("emotion_happy", foreground=self.colors["success"])
        self.text_area.tag_configure("emotion_sad", foreground=self.colors["accent_light"])
        self.text_area.tag_configure("emotion_mysterious", foreground=self.colors["puzzle"])
        self.text_area.tag_configure("clue_text", foreground=self.colors["clue"], font=("Microsoft YaHei", 11, "italic"))
        self.text_area.tag_configure("puzzle_text", foreground=self.colors["puzzle"], font=("Microsoft YaHei", 11, "bold"))
        self.text_area.tag_configure("important", foreground=self.colors["warning"], font=("Microsoft YaHei", 11, "bold"))
        self.text_area.tag_configure("title", foreground=self.colors["accent"], font=("Microsoft YaHei", 14, "bold"))
        
        options_frame = tk.LabelFrame(parent, text="选择",
                                       font=("Microsoft YaHei", 11, "bold"),
                                       bg=self.colors["bg_secondary"],
                                       fg=self.colors["text"],
                                       relief=tk.GROOVE)
        options_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        self.options_container = tk.Frame(options_frame, bg=self.colors["bg_secondary"])
        self.options_container.pack(fill=tk.X, padx=10, pady=10)
    
    def _update_progress(self):
        self.progress_labels["collected_clues"].config(
            text=f"{len(self.state.collected_clues)}/{len(self.game_data.clues)}"
        )
        self.progress_labels["solved_puzzles"].config(
            text=f"{len(self.state.solved_puzzles)}/{len(self.game_data.puzzles)}"
        )
        self.progress_labels["achievements"].config(
            text=f"{len(self.state.unlocked_achievements)}/{len(self.game_data.achievements)}"
        )
        
        if self.state.playthrough_start_time:
            elapsed = int((datetime.now() - self.state.playthrough_start_time).total_seconds())
            minutes, seconds = divmod(elapsed, 60)
            self.playtime_label.config(text=f"游戏时间: {minutes}:{seconds:02d}")
    
    def _display_node(self, node_id: str):
        if node_id == "restart_game":
            self._start_new_game()
            return
        elif node_id == "main_menu":
            self._create_main_menu()
            return
        
        if node_id not in self.game_data.story_nodes:
            messagebox.showerror("错误", f"找不到剧情节点: {node_id}")
            return
        
        node = self.game_data.story_nodes[node_id]
        
        if node_id not in self.state.visited_nodes:
            self.state.visited_nodes.append(node_id)
        
        if "check_clue" in node.__dict__ and node.check_clue:
            check = node.check_clue
            if check["clue_id"] in self.state.collected_clues:
                self._display_node(check["success_node"])
            else:
                self._display_node(check["fail_node"])
            return
        
        if "story_branch" in node.__dict__ and node.story_branch and not self.state.current_story_branch:
            self.state.current_story_branch = node.story_branch
            self._show_branch_notification(node.story_branch)
        
        self.state.current_node_id = node_id
        
        self._play_node_transition(node)
        
        self.text_area.config(state=tk.NORMAL)
        self.text_area.delete(1.0, tk.END)
        
        if node.tag:
            self.node_tag_label.config(text=f"📍 {node.tag}")
        else:
            self.node_tag_label.config(text="")
        
        self._insert_story_text(node)
        
        self.text_area.config(state=tk.DISABLED)
        self.text_area.see(tk.END)
        
        if node.clue and node.clue["id"] not in self.state.collected_clues:
            self._add_clue(node.clue)
        
        for widget in self.options_container.winfo_children():
            widget.destroy()
        
        if node.options:
            for i, option in enumerate(node.options):
                if "hidden" in option and option["hidden"]:
                    if not self._should_show_hidden_option(option):
                        continue
                
                btn_text = option["text"]
                if "story_branch" in option:
                    branch_icons = {
                        StoryLine.TRUTH: "⚡",
                        StoryLine.ADVENTURE: "🗺️",
                        StoryLine.MYSTERY: "🔍"
                    }
                    icon = branch_icons.get(option["story_branch"], "")
                    btn_text = f"{icon} {btn_text}"
                
                btn = tk.Button(self.options_container,
                               text=btn_text,
                               font=("Microsoft YaHei", 11),
                               bg=self.colors["bg_light"],
                               fg=self.colors["text"],
                               activebackground=self.colors["accent"],
                               activeforeground="#ffffff",
                               relief=tk.FLAT,
                               cursor="hand2",
                               padx=20,
                               pady=12,
                               wraplength=700,
                               justify=tk.LEFT,
                               command=lambda n=option["next_node"], o=option: self._select_option(n, o))
                btn.pack(fill=tk.X, pady=5)
        
        self._update_progress()
        
        if node.is_ending:
            self._handle_ending(node)
    
    def _play_node_transition(self, node: StoryNode):
        self.text_area.config(state=tk.NORMAL)
        self.text_area.delete(1.0, tk.END)
        self.text_area.insert(tk.END, "正在加载...")
        self.text_area.config(state=tk.DISABLED)
        self.root.update()
    
    def _insert_story_text(self, node: StoryNode):
        lines = node.text.split("\n")
        
        for line in lines:
            if line.startswith("【") and line.endswith("】"):
                self.text_area.insert(tk.END, line + "\n\n", "title")
            elif line.strip().startswith("-"):
                self.text_area.insert(tk.END, line + "\n", "important")
            elif "：" in line and len(line.split("：")[0]) < 10:
                parts = line.split("：", 1)
                if node.character:
                    self.text_area.insert(tk.END, parts[0], "character")
                else:
                    self.text_area.insert(tk.END, parts[0])
                self.text_area.insert(tk.END, "：" + parts[1] + "\n")
            else:
                self.text_area.insert(tk.END, line + "\n")
    
    def _should_show_hidden_option(self, option: Dict) -> bool:
        if "required_clues" in option:
            for clue_id in option["required_clues"]:
                if clue_id not in self.state.collected_clues:
                    return False
        
        if "required_puzzles" in option:
            for puzzle_id in option["required_puzzles"]:
                if puzzle_id not in self.state.solved_puzzles:
                    return False
        
        return True
    
    def _select_option(self, next_node: str, option_data: Dict):
        if "story_branch" in option_data and option_data["story_branch"]:
            if option_data["story_branch"] == StoryLine.TRUTH:
                self._unlock_achievement("truth_seeker")
            elif option_data["story_branch"] == StoryLine.ADVENTURE:
                self._unlock_achievement("adventurer_spirit")
            elif option_data["story_branch"] == StoryLine.MYSTERY:
                self._unlock_achievement("detective_mind")
        
        if "choice_key" in option_data:
            if option_data["choice_key"] not in self.state.choices_made:
                self.state.choices_made.append(option_data["choice_key"])
        
        self._display_node(next_node)
    
    def _show_branch_notification(self, branch: str):
        branch_names = {
            StoryLine.TRUTH: ("真相主线", "你选择了追寻真相的道路。这条路将揭示知识守护者最深的秘密。", "#4ade80"),
            StoryLine.ADVENTURE: ("冒险主线", "你选择了冒险的道路。宝藏、谜题和危险在前方等待着你。", "#60a5fa"),
            StoryLine.MYSTERY: ("悬疑主线", "你选择了探索阴谋的道路。不是所有的守护者都是好人...", "#c084fc")
        }
        
        if branch in branch_names:
            name, desc, color = branch_names[branch]
            messagebox.showinfo("剧情分支", f"【{name}】\n\n{desc}")
    
    def _add_clue(self, clue_data: Dict):
        clue_id = clue_data["id"]
        if clue_id not in self.state.collected_clues:
            self.state.collected_clues.append(clue_id)
            self.state.clues_data[clue_id] = clue_data
            self.clues_listbox.insert(tk.END, clue_data["name"])
            
            self._show_clue_notification(clue_data)
            
            if len(self.state.collected_clues) == 1:
                self._unlock_achievement("first_step")
            
            if len(self.state.collected_clues) >= len(self.game_data.clues):
                self._unlock_achievement("clue_collector")
    
    def _show_clue_notification(self, clue_data: Dict):
        top = tk.Toplevel(self.root)
        top.title("获得线索！")
        top.geometry("350x180")
        top.configure(bg=self.colors["bg_secondary"])
        top.resizable(False, False)
        top.transient(self.root)
        top.grab_set()
        
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - 175
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - 90
        top.geometry(f"+{x}+{y}")
        
        tk.Label(top, text="✨ 获得新线索！",
                 font=("Microsoft YaHei", 14, "bold"),
                 bg=self.colors["bg_secondary"],
                 fg=self.colors["clue"]).pack(pady=(20, 10))
        
        tk.Label(top, text=clue_data["name"],
                 font=("Microsoft YaHei", 12, "bold"),
                 bg=self.colors["bg_secondary"],
                 fg=self.colors["text"]).pack(pady=5)
        
        tk.Label(top, text=clue_data["description"],
                 font=("Microsoft YaHei", 10),
                 bg=self.colors["bg_secondary"],
                 fg=self.colors["text_dim"],
                 wraplength=300).pack(pady=5, padx=20)
        
        tk.Button(top, text="确定",
                  font=("Microsoft YaHei", 10),
                  bg=self.colors["clue"],
                  fg="#ffffff",
                  activebackground=self.colors["accent"],
                  relief=tk.FLAT,
                  cursor="hand2",
                  padx=30,
                  pady=5,
                  command=top.destroy).pack(pady=(15, 20))
    
    def _on_clue_selected(self, event):
        selection = self.clues_listbox.curselection()
        if selection:
            index = selection[0]
            if index < len(self.state.collected_clues):
                clue_id = self.state.collected_clues[index]
                if clue_id in self.state.clues_data:
                    clue = self.state.clues_data[clue_id]
                    self.clue_detail_label.config(text=clue["description"])
    
    def _check_desk_puzzle(self):
        self._check_puzzle("desk_password")
    
    def _check_math_puzzle(self):
        self._check_puzzle("math_sequence")
    
    def _check_color_puzzle(self):
        self._check_puzzle("color_puzzle")
    
    def _check_final_puzzle(self):
        self._check_puzzle("final_puzzle")
    
    def _check_riddle_puzzle(self):
        self._check_puzzle("riddle_door")
    
    def _check_mirror_puzzle(self):
        self._check_puzzle("mirror_puzzle")
    
    def _check_coin_puzzle(self):
        self._check_puzzle("coin_puzzle")
    
    def _check_anagram_puzzle(self):
        self._check_puzzle("anagram_puzzle")
    
    def _check_map_puzzle(self):
        self._check_puzzle("map_box")
    
    def _check_safe_puzzle(self):
        self._check_puzzle("safe_password")
    
    def _check_puzzle(self, puzzle_id: str):
        if puzzle_id not in self.game_data.puzzles:
            return
        
        puzzle = self.game_data.puzzles[puzzle_id]
        
        if puzzle.required_clues:
            missing_clues = []
            for clue_id in puzzle.required_clues:
                if clue_id not in self.state.collected_clues:
                    if clue_id in self.game_data.clues:
                        missing_clues.append(self.game_data.clues[clue_id].name)
                    else:
                        missing_clues.append(clue_id)
            
            if missing_clues:
                messagebox.showwarning("缺少线索", 
                    f"你似乎缺少一些关键线索...\n\n需要的线索：{', '.join(missing_clues)}\n\n继续探索，收集更多线索后再试试。")
                return
        
        if puzzle.type in ["number", "word", "riddle", "mirror", "balance"]:
            user_answer = simpledialog.askstring("谜题", f"【{puzzle.name}】\n\n请输入答案：")
            
            if user_answer is None:
                return
            
            user_answer = user_answer.strip().upper()
            correct_answer = str(puzzle.answer).upper()
            
            if user_answer == correct_answer:
                self._puzzle_solved(puzzle)
            else:
                self._puzzle_failed(puzzle)
        
        elif puzzle.type == "sequence":
            self._show_sequence_puzzle(puzzle)
    
    def _show_sequence_puzzle(self, puzzle: Puzzle):
        top = tk.Toplevel(self.root)
        top.title(puzzle.name)
        top.geometry("400x300")
        top.configure(bg=self.colors["bg_secondary"])
        top.resizable(False, False)
        top.transient(self.root)
        top.grab_set()
        
        tk.Label(top, text=f"【{puzzle.name}】",
                 font=("Microsoft YaHei", 14, "bold"),
                 bg=self.colors["bg_secondary"],
                 fg=self.colors["puzzle"]).pack(pady=20)
        
        sequence_frame = tk.Frame(top, bg=self.colors["bg_secondary"])
        sequence_frame.pack(pady=20)
        
        colors = ["red", "blue", "green"]
        color_names = {"red": "红", "blue": "蓝", "green": "绿"}
        selected_sequence = []
        
        sequence_display = tk.Label(top, text="当前顺序：",
                                    font=("Microsoft YaHei", 11),
                                    bg=self.colors["bg_secondary"],
                                    fg=self.colors["text"])
        sequence_display.pack(pady=10)
        
        def add_color(color):
            if len(selected_sequence) < 3:
                selected_sequence.append(color)
                display_text = "当前顺序：" + " → ".join([color_names[c] for c in selected_sequence])
                sequence_display.config(text=display_text)
        
        def clear_sequence():
            selected_sequence.clear()
            sequence_display.config(text="当前顺序：")
        
        def submit_sequence():
            if len(selected_sequence) != 3:
                messagebox.showwarning("提示", "请选择3个颜色！")
                return
            
            if selected_sequence == puzzle.answer:
                top.destroy()
                self._puzzle_solved(puzzle)
            else:
                self._puzzle_failed(puzzle)
        
        btn_frame = tk.Frame(sequence_frame, bg=self.colors["bg_secondary"])
        btn_frame.pack()
        
        for color in colors:
            btn = tk.Button(btn_frame, text=color_names[color],
                           font=("Microsoft YaHei", 12, "bold"),
                           bg=color if color != "red" else "#ef4444",
                           fg="#ffffff",
                           width=8,
                           height=2,
                           relief=tk.RAISED,
                           cursor="hand2",
                           command=lambda c=color: add_color(c))
            btn.pack(side=tk.LEFT, padx=10)
        
        control_frame = tk.Frame(top, bg=self.colors["bg_secondary"])
        control_frame.pack(pady=20)
        
        tk.Button(control_frame, text="清除",
                  font=("Microsoft YaHei", 10),
                  bg=self.colors["bg_light"],
                  fg=self.colors["text"],
                  padx=20,
                  command=clear_sequence).pack(side=tk.LEFT, padx=5)
        
        tk.Button(control_frame, text="确定",
                  font=("Microsoft YaHei", 10, "bold"),
                  bg=self.colors["accent"],
                  fg="#ffffff",
                  padx=30,
                  command=submit_sequence).pack(side=tk.LEFT, padx=5)
        
        tk.Button(control_frame, text="提示",
                  font=("Microsoft YaHei", 10),
                  bg=self.colors["warning"],
                  fg="#000000",
                  padx=20,
                  command=lambda: self._show_hint(puzzle)).pack(side=tk.LEFT, padx=5)
    
    def _puzzle_solved(self, puzzle: Puzzle):
        if puzzle.id not in self.state.solved_puzzles:
            self.state.solved_puzzles.append(puzzle.id)
        
        messagebox.showinfo("🎉 正确！", 
            f"恭喜你解开了【{puzzle.name}】！\n\n你的智慧令人印象深刻。")
        
        if len(self.state.solved_puzzles) >= len(self.game_data.puzzles):
            self._unlock_achievement("puzzle_master")
        
        success_nodes = {
            "desk_password": "desk_unlocked",
            "math_sequence": "math_puzzle_solved",
            "color_puzzle": "color_puzzle_solved",
            "final_puzzle": "true_guardian_ending",
            "riddle_door": "riddle_puzzle_solved",
            "mirror_puzzle": "mirror_puzzle_solved",
            "coin_puzzle": "coin_puzzle_solved",
            "anagram_puzzle": "book_opened",
            "map_box": "map_box_opened",
            "safe_password": "safe_opened"
        }
        
        if puzzle.id in success_nodes:
            self._display_node(success_nodes[puzzle.id])
    
    def _puzzle_failed(self, puzzle: Puzzle):
        if puzzle.id not in self.state.puzzle_hints_used:
            self.state.puzzle_hints_used[puzzle.id] = 0
        
        hint_index = min(self.state.puzzle_hints_used[puzzle.id], len(puzzle.hints) - 1)
        hint = puzzle.hints[hint_index]
        
        result = messagebox.askyesno("❌ 答案不正确", 
            f"这个答案似乎不对...\n\n需要提示吗？\n\n【提示等级 {hint_index + 1}】\n{hint}")
        
        if result:
            self.state.puzzle_hints_used[puzzle.id] = hint_index + 1
    
    def _show_hint(self, puzzle: Puzzle):
        if puzzle.id not in self.state.puzzle_hints_used:
            self.state.puzzle_hints_used[puzzle.id] = 0
        
        hint_index = min(self.state.puzzle_hints_used[puzzle.id], len(puzzle.hints) - 1)
        hint = puzzle.hints[hint_index]
        
        messagebox.showinfo("💡 提示", 
            f"【提示等级 {hint_index + 1}】\n\n{hint}")
        
        self.state.puzzle_hints_used[puzzle.id] = hint_index + 1
    
    def _show_combine_dialog(self):
        combinable_clues = [cid for cid in self.state.collected_clues 
                           if cid in self.game_data.clues and self.game_data.clues[cid].combinable]
        
        if len(combinable_clues) < 2:
            messagebox.showinfo("提示", "你还没有收集到足够的可组合线索。\n\n继续探索，收集更多线索！")
            return
        
        top = tk.Toplevel(self.root)
        top.title("🔗 线索组合")
        top.geometry("500x400")
        top.configure(bg=self.colors["bg_secondary"])
        top.resizable(False, False)
        top.transient(self.root)
        top.grab_set()
        
        tk.Label(top, text="选择要组合的线索（选择2-3个）",
                 font=("Microsoft YaHei", 12, "bold"),
                 bg=self.colors["bg_secondary"],
                 fg=self.colors["text"]).pack(pady=20)
        
        list_frame = tk.Frame(top, bg=self.colors["bg_secondary"])
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20)
        
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        listbox = tk.Listbox(list_frame,
                             font=("Microsoft YaHei", 11),
                             bg=self.colors["bg_light"],
                             fg=self.colors["text"],
                             selectbackground=self.colors["accent"],
                             selectforeground="#ffffff",
                             selectmode=tk.MULTIPLE,
                             yscrollcommand=scrollbar.set,
                             height=10)
        listbox.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=listbox.yview)
        
        clue_map = {}
        for cid in combinable_clues:
            if cid in self.state.clues_data:
                clue = self.state.clues_data[cid]
                idx = listbox.size()
                listbox.insert(tk.END, f"{clue['name']}")
                clue_map[idx] = cid
        
        def attempt_combine():
            selected = listbox.curselection()
            if len(selected) < 2 or len(selected) > 3:
                messagebox.showwarning("提示", "请选择2-3个线索进行组合！")
                return
            
            selected_ids = tuple(sorted([clue_map[i] for i in selected]))
            
            for combo_pair, result in self.game_data.clue_combinations.items():
                if set(selected_ids) == set(combo_pair):
                    if result["result"] not in self.state.collected_clues:
                        new_clue = {
                            "id": result["result"],
                            "name": result["name"],
                            "description": result["description"]
                        }
                        self._add_clue(new_clue)
                        self.state.combined_clues.append(selected_ids)
                        
                        total_combinations = len(self.game_data.clue_combinations)
                        if len(self.state.combined_clues) >= total_combinations:
                            self._unlock_achievement("combo_master")
                    
                    top.destroy()
                    return
            
            messagebox.showinfo("组合失败", "这些线索似乎无法组合...\n\n试试其他组合？")
        
        btn_frame = tk.Frame(top, bg=self.colors["bg_secondary"])
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="尝试组合",
                  font=("Microsoft YaHei", 11, "bold"),
                  bg=self.colors["accent"],
                  fg="#ffffff",
                  padx=30,
                  pady=8,
                  command=attempt_combine).pack(side=tk.LEFT, padx=10)
        
        tk.Button(btn_frame, text="取消",
                  font=("Microsoft YaHei", 11),
                  bg=self.colors["bg_light"],
                  fg=self.colors["text"],
                  padx=30,
                  pady=8,
                  command=top.destroy).pack(side=tk.LEFT, padx=10)
    
    def _unlock_achievement(self, achievement_id: str):
        if achievement_id in self.state.unlocked_achievements:
            return
        
        if achievement_id not in self.game_data.achievements:
            return
        
        achievement = self.game_data.achievements[achievement_id]
        self.state.unlocked_achievements.append(achievement_id)
        achievement.unlocked = True
        achievement.unlocked_at = datetime.now().isoformat()
        
        top = tk.Toplevel(self.root)
        top.overrideredirect(True)
        top.configure(bg=self.colors["bg_light"])
        top.attributes('-alpha', 0.95)
        
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = screen_width - 350
        y = 100
        top.geometry(f"320x100+{x}+{y}")
        
        tk.Label(top, text=f"{achievement.icon} 成就解锁！",
                 font=("Microsoft YaHei", 12, "bold"),
                 bg=self.colors["bg_light"],
                 fg=self.colors["success"]).pack(pady=(15, 5))
        
        tk.Label(top, text=achievement.name,
                 font=("Microsoft YaHei", 11),
                 bg=self.colors["bg_light"],
                 fg=self.colors["text"]).pack()
        
        tk.Label(top, text=achievement.description,
                 font=("Microsoft YaHei", 9),
                 bg=self.colors["bg_light"],
                 fg=self.colors["text_dim"],
                 wraplength=280).pack(pady=(5, 10))
        
        top.after(4000, top.destroy)
    
    def _handle_ending(self, node: StoryNode):
        ending_id = None
        
        if "真正的知识守护者" in node.text:
            ending_id = Ending.TRUE_KNOWLEDGE_GUARDIAN
        elif "冒险者" in node.text and "结局：冒险者" in node.tag:
            ending_id = Ending.ADVENTURER
        elif "名侦探" in node.text:
            ending_id = Ending.MASTER_DETECTIVE
        elif "学者" in node.text:
            ending_id = Ending.SCHOLAR
        elif "背叛" in node.text:
            ending_id = Ending.BETRAYAL
        elif "牺牲" in node.text and "结局：牺牲" in node.tag:
            ending_id = Ending.SACRIFICE
        elif "永恒" in node.text:
            ending_id = Ending.TIMELESS
        elif "启示" in node.text:
            ending_id = Ending.REVELATION
        
        if ending_id and ending_id not in self.state.unlocked_endings:
            self.state.unlocked_endings.append(ending_id)
            
            if len(self.state.unlocked_endings) >= 8:
                self._unlock_achievement("ending_collector")
            
            if ending_id == Ending.TRUE_KNOWLEDGE_GUARDIAN:
                self._unlock_achievement("truth_revealer")
    
    def _quick_save(self):
        slot = simpledialog.askinteger("快速保存", 
            "选择存档槽位 (0-9):",
            minvalue=0, maxvalue=9, initialvalue=0)
        
        if slot is None:
            return
        
        save_name = simpledialog.askstring("存档名称",
            f"为存档 {slot+1} 命名：",
            initialvalue=f"存档 {slot+1}")
        
        if self.save_manager.save_game(self.state, slot, save_name):
            messagebox.showinfo("保存成功", f"游戏已保存到槽位 {slot+1}！")
        else:
            messagebox.showerror("保存失败", "保存游戏时出错！")
    
    def _show_load_menu(self):
        saves = self.save_manager.list_saves()
        
        top = tk.Toplevel(self.root)
        top.title("📂 读取存档")
        top.geometry("600x450")
        top.configure(bg=self.colors["bg_secondary"])
        top.resizable(False, False)
        top.transient(self.root)
        top.grab_set()
        
        tk.Label(top, text="选择要读取的存档",
                 font=("Microsoft YaHei", 14, "bold"),
                 bg=self.colors["bg_secondary"],
                 fg=self.colors["text"]).pack(pady=20)
        
        columns = ("slot", "name", "node", "time", "playtime")
        tree = ttk.Treeview(top, columns=columns, show="headings", height=8)
        
        tree.heading("slot", text="槽位")
        tree.heading("name", text="存档名称")
        tree.heading("node", text="当前位置")
        tree.heading("time", text="保存时间")
        tree.heading("playtime", text="游戏时间")
        
        tree.column("slot", width=50, anchor=tk.CENTER)
        tree.column("name", width=120, anchor=tk.W)
        tree.column("node", width=100, anchor=tk.W)
        tree.column("time", width=150, anchor=tk.W)
        tree.column("playtime", width=80, anchor=tk.CENTER)
        
        tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        slot_map = {}
        branch_names = {
            StoryLine.TRUTH: "真相",
            StoryLine.ADVENTURE: "冒险",
            StoryLine.MYSTERY: "悬疑"
        }
        
        for save in saves:
            playtime_min = save["playtime"] // 60
            playtime_sec = save["playtime"] % 60
            branch_display = branch_names.get(save.get("branch"), "")
            if branch_display:
                branch_display = f"({branch_display})"
            
            item = tree.insert("", tk.END, values=(
                save["slot"] + 1,
                save["name"],
                f"{save['node']} {branch_display}",
                save["timestamp"][:19].replace("T", " "),
                f"{playtime_min}:{playtime_sec:02d}"
            ))
            slot_map[item] = save["slot"]
        
        def load_selected():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("提示", "请选择一个存档！")
                return
            
            slot = slot_map[selected[0]]
            if self.save_manager.load_game(self.state, slot):
                top.destroy()
                if not hasattr(self, 'text_area'):
                    self._create_game_interface()
                self._display_node(self.state.current_node_id)
                
                self.clues_listbox.delete(0, tk.END)
                for clue_id in self.state.collected_clues:
                    if clue_id in self.state.clues_data:
                        self.clues_listbox.insert(tk.END, self.state.clues_data[clue_id]["name"])
                
                messagebox.showinfo("读取成功", "存档已读取！")
            else:
                messagebox.showerror("读取失败", "读取存档时出错！")
        
        btn_frame = tk.Frame(top, bg=self.colors["bg_secondary"])
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="读取存档",
                  font=("Microsoft YaHei", 11, "bold"),
                  bg=self.colors["accent"],
                  fg="#ffffff",
                  padx=30,
                  pady=8,
                  command=load_selected).pack(side=tk.LEFT, padx=10)
        
        tk.Button(btn_frame, text="取消",
                  font=("Microsoft YaHei", 11),
                  bg=self.colors["bg_light"],
                  fg=self.colors["text"],
                  padx=30,
                  pady=8,
                  command=top.destroy).pack(side=tk.LEFT, padx=10)
        
        tk.Button(btn_frame, text="新游戏",
                  font=("Microsoft YaHei", 11),
                  bg=self.colors["success"],
                  fg="#ffffff",
                  padx=30,
                  pady=8,
                  command=lambda: (top.destroy(), self._start_new_game())).pack(side=tk.LEFT, padx=10)
    
    def _show_story_recap(self):
        if not self.state.visited_nodes:
            messagebox.showinfo("提示", "你还没有探索任何剧情！")
            return
        
        top = tk.Toplevel(self.root)
        top.title("📖 剧情回顾")
        top.geometry("700x500")
        top.configure(bg=self.colors["bg_secondary"])
        top.resizable(True, True)
        top.transient(self.root)
        
        tk.Label(top, text="已探索的剧情节点",
                 font=("Microsoft YaHei", 14, "bold"),
                 bg=self.colors["bg_secondary"],
                 fg=self.colors["text"]).pack(pady=10)
        
        text_frame = tk.Frame(top, bg=self.colors["bg_secondary"])
        text_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        scrollbar = tk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        text_area = tk.Text(text_frame,
                           font=("Microsoft YaHei", 10),
                           bg=self.colors["bg_light"],
                           fg=self.colors["text"],
                           wrap=tk.WORD,
                           padx=15,
                           pady=15,
                           yscrollcommand=scrollbar.set)
        text_area.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=text_area.yview)
        
        for i, node_id in enumerate(self.state.visited_nodes, 1):
            if node_id in self.game_data.story_nodes:
                node = self.game_data.story_nodes[node_id]
                tag_text = f"【{node.tag}】" if node.tag else ""
                preview = node.text[:100] + "..." if len(node.text) > 100 else node.text
                
                text_area.insert(tk.END, f"\n{'='*50}\n")
                text_area.insert(tk.END, f"{i}. {node_id} {tag_text}\n\n", "title")
                text_area.insert(tk.END, f"{preview}\n")
        
        text_area.config(state=tk.DISABLED)
        
        stats_frame = tk.Frame(top, bg=self.colors["bg_secondary"])
        stats_frame.pack(fill=tk.X, padx=20, pady=10)
        
        stats_text = f"已访问节点: {len(self.state.visited_nodes)} | "
        stats_text += f"已收集线索: {len(self.state.collected_clues)} | "
        stats_text += f"已解谜题: {len(self.state.solved_puzzles)}"
        
        tk.Label(stats_frame, text=stats_text,
                 font=("Microsoft YaHei", 10),
                 bg=self.colors["bg_secondary"],
                 fg=self.colors["text_dim"]).pack()
        
        tk.Button(top, text="关闭",
                  font=("Microsoft YaHei", 11),
                  bg=self.colors["bg_light"],
                  fg=self.colors["text"],
                  padx=30,
                  pady=8,
                  command=top.destroy).pack(pady=10)
    
    def _show_achievements_menu(self):
        top = tk.Toplevel(self.root)
        top.title("🏆 成就系统")
        top.geometry("600x500")
        top.configure(bg=self.colors["bg_secondary"])
        top.resizable(True, True)
        top.transient(self.root)
        
        tk.Label(top, text="成就系统",
                 font=("Microsoft YaHei", 16, "bold"),
                 bg=self.colors["bg_secondary"],
                 fg=self.colors["accent"]).pack(pady=20)
        
        unlocked = len(self.state.unlocked_achievements)
        total = len(self.game_data.achievements)
        
        tk.Label(top, text=f"已解锁: {unlocked}/{total}",
                 font=("Microsoft YaHei", 12),
                 bg=self.colors["bg_secondary"],
                 fg=self.colors["text"]).pack(pady=(0, 20))
        
        progress = ttk.Progressbar(top, length=400, mode='determinate')
        progress.pack(pady=10)
        progress['value'] = (unlocked / total * 100) if total > 0 else 0
        
        frame = tk.Frame(top, bg=self.colors["bg_secondary"])
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        canvas = tk.Canvas(frame, bg=self.colors["bg_secondary"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors["bg_secondary"])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        for aid, achievement in self.game_data.achievements.items():
            is_unlocked = aid in self.state.unlocked_achievements
            
            item_frame = tk.Frame(scrollable_frame, 
                                  bg=self.colors["bg_light"] if is_unlocked else self.colors["bg_secondary"],
                                  relief=tk.GROOVE if is_unlocked else tk.FLAT,
                                  padx=10, pady=10)
            item_frame.pack(fill=tk.X, pady=5, padx=5)
            
            icon_label = tk.Label(item_frame,
                                  text=achievement.icon if is_unlocked else "🔒",
                                  font=("Microsoft YaHei", 20),
                                  bg=self.colors["bg_light"] if is_unlocked else self.colors["bg_secondary"],
                                  fg=self.colors["success"] if is_unlocked else self.colors["text_dim"])
            icon_label.pack(side=tk.LEFT, padx=10)
            
            info_frame = tk.Frame(item_frame,
                                  bg=self.colors["bg_light"] if is_unlocked else self.colors["bg_secondary"])
            info_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            name_text = achievement.name if is_unlocked else "???"
            tk.Label(info_frame, text=name_text,
                    font=("Microsoft YaHei", 11, "bold"),
                    bg=self.colors["bg_light"] if is_unlocked else self.colors["bg_secondary"],
                    fg=self.colors["text"] if is_unlocked else self.colors["text_dim"]).pack(anchor=tk.W)
            
            desc_text = achievement.description if is_unlocked else "继续游戏以解锁此成就"
            tk.Label(info_frame, text=desc_text,
                    font=("Microsoft YaHei", 9),
                    bg=self.colors["bg_light"] if is_unlocked else self.colors["bg_secondary"],
                    fg=self.colors["text_dim"],
                    wraplength=400).pack(anchor=tk.W)
        
        tk.Button(top, text="关闭",
                  font=("Microsoft YaHei", 11),
                  bg=self.colors["bg_light"],
                  fg=self.colors["text"],
                  padx=30,
                  pady=8,
                  command=top.destroy).pack(pady=20)
    
    def _show_settings_menu(self):
        top = tk.Toplevel(self.root)
        top.title("⚙️ 游戏设置")
        top.geometry("400x350")
        top.configure(bg=self.colors["bg_secondary"])
        top.resizable(False, False)
        top.transient(self.root)
        top.grab_set()
        
        tk.Label(top, text="游戏设置",
                 font=("Microsoft YaHei", 16, "bold"),
                 bg=self.colors["bg_secondary"],
                 fg=self.colors["accent"]).pack(pady=20)
        
        difficulty_frame = tk.LabelFrame(top, text="难度设置",
                                         font=("Microsoft YaHei", 11, "bold"),
                                         bg=self.colors["bg_secondary"],
                                         fg=self.colors["text"])
        difficulty_frame.pack(fill=tk.X, padx=20, pady=10)
        
        difficulty_var = tk.StringVar(value=self.state.difficulty)
        
        tk.Radiobutton(difficulty_frame, text="简单（更多提示）",
                       font=("Microsoft YaHei", 10),
                       bg=self.colors["bg_secondary"],
                       fg=self.colors["text"],
                       selectcolor=self.colors["accent"],
                       variable=difficulty_var, value=Difficulty.EASY).pack(anchor=tk.W, padx=20, pady=5)
        
        tk.Radiobutton(difficulty_frame, text="普通",
                       font=("Microsoft YaHei", 10),
                       bg=self.colors["bg_secondary"],
                       fg=self.colors["text"],
                       selectcolor=self.colors["accent"],
                       variable=difficulty_var, value=Difficulty.NORMAL).pack(anchor=tk.W, padx=20, pady=5)
        
        tk.Radiobutton(difficulty_frame, text="困难（无提示）",
                       font=("Microsoft YaHei", 10),
                       bg=self.colors["bg_secondary"],
                       fg=self.colors["text"],
                       selectcolor=self.colors["accent"],
                       variable=difficulty_var, value=Difficulty.HARD).pack(anchor=tk.W, padx=20, pady=5)
        
        auto_save_var = tk.BooleanVar(value=self.state.auto_save_enabled)
        tk.Checkbutton(top, text="启用自动保存",
                      font=("Microsoft YaHei", 10),
                      bg=self.colors["bg_secondary"],
                      fg=self.colors["text"],
                      selectcolor=self.colors["accent"],
                      variable=auto_save_var).pack(pady=10)
        
        def save_settings():
            self.state.difficulty = difficulty_var.get()
            self.state.auto_save_enabled = auto_save_var.get()
            messagebox.showinfo("设置", "设置已保存！")
            top.destroy()
        
        btn_frame = tk.Frame(top, bg=self.colors["bg_secondary"])
        btn_frame.pack(pady=30)
        
        tk.Button(btn_frame, text="保存设置",
                  font=("Microsoft YaHei", 11, "bold"),
                  bg=self.colors["success"],
                  fg="#ffffff",
                  padx=30,
                  pady=8,
                  command=save_settings).pack(side=tk.LEFT, padx=10)
        
        tk.Button(btn_frame, text="取消",
                  font=("Microsoft YaHei", 11),
                  bg=self.colors["bg_light"],
                  fg=self.colors["text"],
                  padx=30,
                  pady=8,
                  command=top.destroy).pack(side=tk.LEFT, padx=10)
        
        tk.Button(btn_frame, text="恢复默认",
                  font=("Microsoft YaHei", 11),
                  bg=self.colors["warning"],
                  fg="#000000",
                  padx=30,
                  pady=8,
                  command=lambda: (difficulty_var.set(Difficulty.NORMAL), auto_save_var.set(True))).pack(side=tk.LEFT, padx=10)


def main():
    root = tk.Tk()
    app = TextAdventureGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
