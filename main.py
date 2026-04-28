import tkinter as tk
from tkinter import messagebox, simpledialog
import json
import os

class TextAdventureGame:
    def __init__(self, root):
        self.root = root
        self.root.title("文字冒险解谜游戏")
        self.root.geometry("700x550")
        self.root.resizable(False, False)
        
        self.current_node_id = "start"
        self.collected_clues = []
        self.solved_puzzles = []
        
        self.load_game_data()
        self.create_widgets()
        self.display_node(self.current_node_id)
    
    def load_game_data(self):
        self.nodes = {
            "start": {
                "text": "你在一个陌生的房间中醒来，四周一片昏暗。空气中弥漫着陈旧的灰尘味道。你注意到房间里有一扇紧锁的门，墙上挂着一幅奇怪的画，角落有一个古老的书桌。",
                "options": [
                    {"text": "查看墙上的画", "next_node": "look_at_painting"},
                    {"text": "检查古老的书桌", "next_node": "check_desk"},
                    {"text": "尝试打开门", "next_node": "try_door"}
                ],
                "clue": None
            },
            
            "look_at_painting": {
                "text": "你走近那幅画。画中描绘的是一个古老的图书馆，书架上摆满了书籍。在画的右下角，你注意到有一行小字：'知识的大门向数字47敞开'。",
                "options": [
                    {"text": "回到房间中央", "next_node": "start"}
                ],
                "clue": {
                    "id": "painting_hint",
                    "name": "画中的提示",
                    "description": "画中写着'知识的大门向数字47敞开'"
                }
            },
            
            "check_desk": {
                "text": "你走到书桌前。书桌有几个抽屉，其中一个抽屉上有一把三位数的密码锁。",
                "options": [
                    {"text": "尝试打开密码锁", "next_node": "puzzle_desk_lock"},
                    {"text": "回到房间中央", "next_node": "start"}
                ],
                "clue": None
            },
            
            "puzzle_desk_lock": {
                "text": "抽屉的密码锁需要输入三位数。根据你已收集的线索，你能猜出密码吗？",
                "options": [
                    {"text": "输入密码", "next_node": "check_desk_puzzle"},
                    {"text": "返回", "next_node": "check_desk"}
                ],
                "clue": None,
                "puzzle": {
                    "id": "desk_password",
                    "type": "number",
                    "answer": "047",
                    "hint": "想想画中的提示...",
                    "success_node": "desk_unlocked",
                    "fail_node": "puzzle_desk_lock"
                }
            },
            
            "desk_unlocked": {
                "text": "密码正确！抽屉打开了。里面有一把生锈的钥匙和一张纸条，纸条上写着：'书架第3层的秘密等待着你'。",
                "options": [
                    {"text": "回到房间中央", "next_node": "start"}
                ],
                "clue": {
                    "id": "rusty_key",
                    "name": "生锈的钥匙",
                    "description": "一把看起来很古老的钥匙"
                }
            },
            
            "try_door": {
                "text": "你走到门前，发现门锁着。门把手旁边有一个钥匙孔，看起来正好可以插入一把钥匙。",
                "options": [
                    {"text": "使用钥匙开门", "next_node": "use_key_on_door"},
                    {"text": "回到房间中央", "next_node": "start"}
                ],
                "clue": None
            },
            
            "use_key_on_door": {
                "text": "你检查了自己的物品...",
                "options": [],
                "clue": None,
                "check_clue": {
                    "clue_id": "rusty_key",
                    "success_node": "door_opened",
                    "fail_node": "no_key"
                }
            },
            
            "no_key": {
                "text": "你还没有找到钥匙。继续探索房间吧。",
                "options": [
                    {"text": "回到房间中央", "next_node": "start"}
                ],
                "clue": None
            },
            
            "door_opened": {
                "text": "钥匙完美地插入了锁孔。随着'咔哒'一声，门缓缓打开，露出了一条昏暗的走廊。走廊尽头似乎有微弱的光芒。",
                "options": [
                    {"text": "进入走廊", "next_node": "corridor"}
                ],
                "clue": None
            },
            
            "corridor": {
                "text": "你走进走廊，墙上挂着几盏昏暗的油灯。走廊两侧有几扇门，但只有中间那扇门虚掩着。门上方的牌子写着'图书馆'。",
                "options": [
                    {"text": "进入图书馆", "next_node": "library"},
                    {"text": "查看其他门", "next_node": "check_other_doors"}
                ],
                "clue": None
            },
            
            "check_other_doors": {
                "text": "你尝试打开其他几扇门，但它们都紧锁着。看来只有图书馆的门可以进入。",
                "options": [
                    {"text": "进入图书馆", "next_node": "library"}
                ],
                "clue": None
            },
            
            "library": {
                "text": "图书馆比你想象的要大得多。高耸的书架几乎触及天花板，书籍散发着古老的气息。房间中央有一张大桌子，桌上摆着一本摊开的古书。",
                "options": [
                    {"text": "查看桌上的古书", "next_node": "check_ancient_book"},
                    {"text": "检查书架第3层", "next_node": "check_shelf_3"}
                ],
                "clue": None
            },
            
            "check_ancient_book": {
                "text": "你走到桌前，仔细阅读古书上的内容。书页上写着：'将字母重新排列，你将发现真相：R-E-B-L-A-M-E-R'。",
                "options": [
                    {"text": "回到图书馆", "next_node": "library"}
                ],
                "clue": {
                    "id": "anagram_hint",
                    "name": "字母谜题",
                    "description": "需要重组的字母：R-E-B-L-A-M-E-R"
                }
            },
            
            "check_shelf_3": {
                "text": "你找到书架第3层，上面有很多书籍。但你注意到其中一本书与众不同，它的封面刻着复杂的图案，似乎需要解开某个谜题才能打开。",
                "options": [
                    {"text": "尝试解开书上的谜题", "next_node": "puzzle_anagram"},
                    {"text": "回到图书馆", "next_node": "library"}
                ],
                "clue": None
            },
            
            "puzzle_anagram": {
                "text": "书的封面上刻着字母排列的谜题。需要输入正确的单词才能打开。（提示：想想你在古书上看到的字母）",
                "options": [
                    {"text": "输入答案", "next_node": "check_anagram_puzzle"},
                    {"text": "返回", "next_node": "check_shelf_3"}
                ],
                "clue": None,
                "puzzle": {
                    "id": "anagram_puzzle",
                    "type": "word",
                    "answer": "REMEMBER",
                    "hint": "字母是R-E-B-L-A-M-E-R...",
                    "success_node": "book_opened",
                    "fail_node": "puzzle_anagram"
                }
            },
            
            "book_opened": {
                "text": "正确！这本书缓缓打开，里面有一张泛黄的纸条和一个精致的放大镜。纸条上写着：'真理隐藏在最小的细节中，去会议室寻找真相'。",
                "options": [
                    {"text": "回到图书馆", "next_node": "library"}
                ],
                "clue": {
                    "id": "magnifying_glass",
                    "name": "精致的放大镜",
                    "description": "一个可以放大细节的工具"
                }
            },
            
            "library": {
                "text": "图书馆比你想象的要大得多。高耸的书架几乎触及天花板，书籍散发着古老的气息。房间中央有一张大桌子，桌上摆着一本摊开的古书。",
                "options": [
                    {"text": "查看桌上的古书", "next_node": "check_ancient_book"},
                    {"text": "检查书架第3层", "next_node": "check_shelf_3"},
                    {"text": "离开图书馆", "next_node": "corridor_2"}
                ],
                "clue": None
            },
            
            "corridor_2": {
                "text": "你回到走廊。现在你知道要去会议室寻找真相。走廊尽头有一个指示牌，上面写着'会议室 →'。",
                "options": [
                    {"text": "前往会议室", "next_node": "meeting_room"}
                ],
                "clue": None
            },
            
            "meeting_room": {
                "text": "会议室里弥漫着神秘的气息。墙上挂着一幅巨大的地图，地图上标记着一个神秘的位置。房间中央的会议桌上有一个上锁的盒子，旁边有一张纸条，上面写着：'答案就在地图之中'。",
                "options": [
                    {"text": "仔细查看地图", "next_node": "examine_map"},
                    {"text": "尝试打开盒子", "next_node": "puzzle_map_box"}
                ],
                "clue": None
            },
            
            "examine_map": {
                "text": "你走近地图仔细查看。地图上标记着一个坐标：北纬29度，东经116度。这似乎是庐山的位置。但更重要的是，你注意到地图角落用很小的字写着：'LUSHAN'。",
                "options": [
                    {"text": "回到会议桌", "next_node": "meeting_room"}
                ],
                "clue": {
                    "id": "map_hint",
                    "name": "地图线索",
                    "description": "地图上标记着LUSHAN"
                }
            },
            
            "puzzle_map_box": {
                "text": "会议桌上的盒子有一个字母密码锁。需要输入正确的单词才能打开。",
                "options": [
                    {"text": "输入密码", "next_node": "check_map_puzzle"},
                    {"text": "返回", "next_node": "meeting_room"}
                ],
                "clue": None,
                "puzzle": {
                    "id": "map_box",
                    "type": "word",
                    "answer": "LUSHAN",
                    "hint": "想想地图上标记的是什么地方...",
                    "success_node": "map_box_opened",
                    "fail_node": "puzzle_map_box"
                }
            },
            
            "map_box_opened": {
                "text": "盒子打开了！里面有一串钥匙和一张文件。文件上写着：'最后的秘密藏在书房的保险箱中，密码是年份的倒转：2102 → 2012'。",
                "options": [
                    {"text": "前往书房", "next_node": "study_room"}
                ],
                "clue": {
                    "id": "study_keys",
                    "name": "书房钥匙",
                    "description": "打开书房门的钥匙"
                }
            },
            
            "study_room": {
                "text": "你用钥匙打开了书房的门。书房里布置典雅，书架上摆满了各种书籍。房间角落里有一个巨大的保险箱，保险箱上有一个数字显示屏，需要输入4位数密码。保险箱旁边有一张便签，上面写着：'今年是2024年，回想过去...'。",
                "options": [
                    {"text": "尝试打开保险箱", "next_node": "puzzle_safe"},
                    {"text": "查看书房", "next_node": "examine_study"}
                ],
                "clue": None
            },
            
            "examine_study": {
                "text": "你仔细查看书房。书架上有很多关于历史和探险的书籍。其中一本书的扉页上写着：'重要的日子：1990'。这似乎是一个年份的提示。",
                "options": [
                    {"text": "回到保险箱旁", "next_node": "study_room"}
                ],
                "clue": {
                    "id": "year_hint",
                    "name": "年份提示",
                    "description": "书中写着重要的日子：1990"
                }
            },
            
            "puzzle_safe": {
                "text": "保险箱需要输入4位数密码。根据文件上的提示'年份的倒转'和你收集的线索，你能猜出密码吗？",
                "options": [
                    {"text": "输入密码", "next_node": "check_safe_puzzle"},
                    {"text": "返回", "next_node": "study_room"}
                ],
                "clue": None,
                "puzzle": {
                    "id": "safe_password",
                    "type": "number",
                    "answer": "0991",
                    "hint": "年份倒转，想想1990倒过来是什么...",
                    "success_node": "safe_opened",
                    "fail_node": "puzzle_safe"
                }
            },
            
            "safe_opened": {
                "text": "保险箱打开了！里面有一份文件和一个神秘的信封。文件上详细记录着一个古老家族的秘密，而信封上写着你的名字。",
                "options": [
                    {"text": "打开信封", "next_node": "ending"}
                ],
                "clue": {
                    "id": "secret_document",
                    "name": "秘密文件",
                    "description": "记录着古老家族秘密的文件"
                }
            },
            
            "ending": {
                "text": "你打开信封，里面是一封信，信上写着：\n\n'亲爱的冒险者，\n\n当你读到这封信时，意味着你已经解开了所有的谜题，找到了隐藏在这座古老建筑中的真相。\n\n这座建筑曾经属于一个神秘的知识守护者家族，他们世代守护着古老的智慧和秘密。你所经历的每一个谜题，都是他们设计的考验——考验你的智慧、耐心和勇气。\n\n现在，真相已经揭晓。你证明了自己有能力成为新一代的知识守护者。这枚戒指（你在信封中发现的一枚古老戒指）就是守护者的象征。\n\n游戏到这里就结束了。感谢你的参与！\n\n—— 知识守护者联盟'",
                "options": [
                    {"text": "重新开始游戏", "next_node": "restart_game"},
                    {"text": "退出游戏", "next_node": "exit_game"}
                ],
                "clue": None,
                "is_ending": True
            }
        }
        
        self.nodes["library"] = {
            "text": "图书馆比你想象的要大得多。高耸的书架几乎触及天花板，书籍散发着古老的气息。房间中央有一张大桌子，桌上摆着一本摊开的古书。",
            "options": [
                {"text": "查看桌上的古书", "next_node": "check_ancient_book"},
                {"text": "检查书架第3层", "next_node": "check_shelf_3"},
                {"text": "离开图书馆", "next_node": "corridor_2"}
            ],
            "clue": None
        }
    
    def create_widgets(self):
        self.text_frame = tk.Frame(self.root, bg="#f5f5f5", padx=10, pady=10)
        self.text_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.text_scrollbar = tk.Scrollbar(self.text_frame)
        self.text_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.text_area = tk.Text(self.text_frame, font=("Microsoft YaHei", 12), wrap=tk.WORD, 
                                 yscrollcommand=self.text_scrollbar.set, state=tk.DISABLED,
                                 bg="#fafafa", fg="#333333", padx=15, pady=15)
        self.text_area.pack(fill=tk.BOTH, expand=True)
        self.text_scrollbar.config(command=self.text_area.yview)
        
        self.clues_frame = tk.LabelFrame(self.root, text="已收集的线索", font=("Microsoft YaHei", 10, "bold"),
                                          bg="#f0f0f0", padx=5, pady=5)
        self.clues_frame.pack(side=tk.LEFT, fill=tk.BOTH, padx=10, pady=(0, 10))
        
        self.clues_listbox = tk.Listbox(self.clues_frame, width=25, height=8, 
                                         font=("Microsoft YaHei", 9), bg="#ffffff")
        self.clues_listbox.pack(fill=tk.BOTH, expand=True)
        self.clues_listbox.bind('<<ListboxSelect>>', self.show_clue_details)
        
        self.clue_detail_label = tk.Label(self.clues_frame, text="选中线索查看详情", 
                                          font=("Microsoft YaHei", 8), wraplength=180,
                                          bg="#f0f0f0", fg="#666666")
        self.clue_detail_label.pack(pady=5)
        
        self.buttons_frame = tk.Frame(self.root, bg="#e0e0e0", padx=10, pady=10)
        self.buttons_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=10, pady=(0, 10))
        
        self.options_frame = tk.Frame(self.buttons_frame, bg="#e0e0e0")
        self.options_frame.pack(fill=tk.BOTH, expand=True)
        
        self.menu_buttons_frame = tk.Frame(self.buttons_frame, bg="#e0e0e0")
        self.menu_buttons_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.save_button = tk.Button(self.menu_buttons_frame, text="保存游戏", 
                                      command=self.save_game, font=("Microsoft YaHei", 10),
                                      bg="#4CAF50", fg="white", padx=10)
        self.save_button.pack(side=tk.LEFT, padx=5)
        
        self.load_button = tk.Button(self.menu_buttons_frame, text="读取存档", 
                                      command=self.load_game, font=("Microsoft YaHei", 10),
                                      bg="#2196F3", fg="white", padx=10)
        self.load_button.pack(side=tk.LEFT, padx=5)
    
    def display_node(self, node_id):
        if node_id == "restart_game":
            self.restart_game()
            return
        elif node_id == "exit_game":
            self.root.quit()
            return
        
        if node_id not in self.nodes:
            messagebox.showerror("错误", f"找不到节点: {node_id}")
            return
        
        node = self.nodes[node_id]
        
        if "check_clue" in node:
            check = node["check_clue"]
            if check["clue_id"] in self.collected_clues:
                self.current_node_id = check["success_node"]
                self.display_node(check["success_node"])
            else:
                self.current_node_id = check["fail_node"]
                self.display_node(check["fail_node"])
            return
        
        self.current_node_id = node_id
        
        self.text_area.config(state=tk.NORMAL)
        self.text_area.delete(1.0, tk.END)
        self.text_area.insert(tk.END, node["text"] + "\n\n")
        self.text_area.config(state=tk.DISABLED)
        
        if node["clue"] and node["clue"]["id"] not in self.collected_clues:
            self.add_clue(node["clue"])
        
        for widget in self.options_frame.winfo_children():
            widget.destroy()
        
        for i, option in enumerate(node["options"]):
            btn = tk.Button(self.options_frame, text=option["text"],
                           command=lambda n=option["next_node"]: self.display_node(n),
                           font=("Microsoft YaHei", 11), bg="#5C6BC0", fg="white",
                           padx=15, pady=8, wraplength=180)
            btn.pack(fill=tk.X, pady=5)
    
    def add_clue(self, clue):
        if clue["id"] not in self.collected_clues:
            self.collected_clues.append(clue["id"])
            self.clues_listbox.insert(tk.END, clue["name"])
            messagebox.showinfo("获得线索", f"你获得了新的线索：\n\n{clue['name']}\n\n{clue['description']}")
    
    def show_clue_details(self, event):
        selection = self.clues_listbox.curselection()
        if selection:
            index = selection[0]
            clue_id = self.collected_clues[index]
            for node_id, node in self.nodes.items():
                if node["clue"] and node["clue"]["id"] == clue_id:
                    self.clue_detail_label.config(text=node["clue"]["description"])
                    break
    
    def solve_puzzle(self, puzzle_id):
        if puzzle_id not in self.solved_puzzles:
            self.solved_puzzles.append(puzzle_id)
    
    def check_desk_puzzle(self):
        self.check_puzzle("desk_password")
    
    def check_anagram_puzzle(self):
        self.check_puzzle("anagram_puzzle")
    
    def check_map_puzzle(self):
        self.check_puzzle("map_box")
    
    def check_safe_puzzle(self):
        self.check_puzzle("safe_password")
    
    def check_puzzle(self, puzzle_id):
        for node_id, node in self.nodes.items():
            if "puzzle" in node and node["puzzle"]["id"] == puzzle_id:
                puzzle = node["puzzle"]
                break
        
        user_answer = simpledialog.askstring("输入答案", f"请输入答案：")
        
        if user_answer is None:
            return
        
        user_answer = user_answer.strip().upper()
        
        if user_answer == puzzle["answer"].upper():
            messagebox.showinfo("正确！", "恭喜你，答案正确！")
            self.solve_puzzle(puzzle_id)
            self.display_node(puzzle["success_node"])
        else:
            messagebox.showinfo("错误", f"答案不正确。\n\n提示：{puzzle['hint']}")
            self.display_node(puzzle["fail_node"])
    
    def save_game(self):
        save_data = {
            "current_node_id": self.current_node_id,
            "collected_clues": self.collected_clues,
            "solved_puzzles": self.solved_puzzles
        }
        
        try:
            with open("savegame.json", "w", encoding="utf-8") as f:
                json.dump(save_data, f, ensure_ascii=False, indent=4)
            messagebox.showinfo("保存成功", "游戏已保存！")
        except Exception as e:
            messagebox.showerror("保存失败", f"保存游戏时出错：{str(e)}")
    
    def load_game(self):
        if not os.path.exists("savegame.json"):
            messagebox.showinfo("无存档", "没有找到存档文件！")
            return
        
        try:
            with open("savegame.json", "r", encoding="utf-8") as f:
                save_data = json.load(f)
            
            self.current_node_id = save_data.get("current_node_id", "start")
            self.collected_clues = save_data.get("collected_clues", [])
            self.solved_puzzles = save_data.get("solved_puzzles", [])
            
            self.clues_listbox.delete(0, tk.END)
            for clue_id in self.collected_clues:
                for node_id, node in self.nodes.items():
                    if node["clue"] and node["clue"]["id"] == clue_id:
                        self.clues_listbox.insert(tk.END, node["clue"]["name"])
                        break
            
            self.display_node(self.current_node_id)
            messagebox.showinfo("读取成功", "游戏已读取！")
        except Exception as e:
            messagebox.showerror("读取失败", f"读取存档时出错：{str(e)}")
    
    def restart_game(self):
        self.current_node_id = "start"
        self.collected_clues = []
        self.solved_puzzles = []
        self.clues_listbox.delete(0, tk.END)
        self.clue_detail_label.config(text="选中线索查看详情")
        self.display_node("start")


def main():
    root = tk.Tk()
    app = TextAdventureGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
