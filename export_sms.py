import os
import re
import subprocess
import time
import xml.etree.ElementTree as ET
from collections import OrderedDict

def run_adb_command(command):
    """执行ADB命令并返回输出"""
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"命令执行失败: {command}\n错误: {result.stderr}")
        return None
    return result.stdout.strip()

def pull_ui_dump(file_path):
    """拉取UI Dump文件到本地"""
    # 生成设备上的临时文件路径
    device_path = f"/sdcard/{os.path.basename(file_path)}"
    
    # 创建UI转储
    run_adb_command(f"adb shell uiautomator dump {device_path}")
    
    # 等待文件生成
    time.sleep(1)
    
    # 拉取文件到本地
    run_adb_command(f"adb pull {device_path} {file_path}")
    
    # 清理设备上的临时文件
    run_adb_command(f"adb shell rm {device_path}")
    
    return os.path.exists(file_path)

def extract_list_items(xml_file):
    """从XML文件中提取列表项信息"""
    items = []
    try:
        tree = ET.parse(xml_file)
        root = tree.getroot()
        
        # 查找所有列表项
        for node in root.iter('node'):   
            if (node.get('resource-id') == 'com.alicom.smartdail:id/list_conversation'):
                # 在列表项中查找子元素
                for lists in node.iter('node'):
                    if (lists.get('class') == 'android.widget.LinearLayout'):
                        item = {
                            'bounds': lists.get('bounds'),
                            'name': None,
                            'time': None,
                            'content': None
                        }
                        # 在列表项中查找子元素
                        for child in lists.iter('node'):
                            resource_id = child.get('resource-id', '')
                            
                            if resource_id == 'com.alicom.smartdail:id/txt_conversation_name':
                                item['name'] = child.get('text')
                            elif resource_id == 'com.alicom.smartdail:id/txt_conversation_time':
                                item['time'] = child.get('text')
                            elif resource_id == 'com.alicom.smartdail:id/txt_conversation_content':
                                item['content'] = child.get('text')
                        
                        # 只添加包含所有信息的有效项
                        if item['name'] and item['time'] and item['content']:
                            items.append(item)
        
    except Exception as e:
        print(f"解析XML错误: {e}")
    print(items)
    return items

def scroll_down():
    run_adb_command(f"adb shell input swipe 500 1600 500 900")

def is_same_as_prev_last(prev_items, current_items):
    """检查当前页最后一项是否与上一页最后一项相同（到达底部）"""
    if not prev_items or not current_items:
        return False
    
    # 比较最后一项的文本内容
    last_prev = prev_items[-1]
    last_current = current_items[-1]
    
    return (last_prev['name'] == last_current['name'] and
            last_prev['time'] == last_current['time'] and
            last_prev['content'] == last_current['content'])

def main():

    # 创建临时目录
    os.makedirs("temp_dumps", exist_ok=True)
    
    all_items = []
    prev_last_item = None
    page = 1
    reached_bottom = False
    
    print("开始收集列表数据...")
    
    while not reached_bottom:
        # 生成临时文件名
        dump_file = f"temp_dumps/page_{page}.xml"
        
        # 获取并拉取UI转储
        if not pull_ui_dump(dump_file):
            print(f"获取页面 {page} 失败")
            break
        
        # 提取列表项
        current_items = extract_list_items(dump_file)
        
        if not current_items:
            print(f"页面 {page} 未找到列表项")
            break
        
        # 检查是否到达底部
        if prev_last_item and is_same_as_prev_last([prev_last_item], current_items):
            print(f"检测到页面 {page} 与前一页末尾相同，停止滚动")
            reached_bottom = True
        else:
            # 添加当前页的新项（过滤重复项）
            for item in current_items:
                # 使用OrderedDict创建可哈希的项表示
                item_key = (item['name'], item['time'], item['content'])
                if item_key not in { (i['name'], i['time'], i['content']) for i in all_items }:
                    all_items.append(item)
            
            # 更新上一页最后一项
            prev_last_item = current_items[-1]
            
            # 滚动到下一页
            print(f"页面 {page} 找到 {len(current_items)} 项，总计 {len(all_items)} 项，继续滚动...")
            scroll_down()
            page += 1
            time.sleep(1.5)  # 等待内容加载
    
    # 最终处理
    if not all_items:
        print("未找到任何列表项")
        return
    
    # 导出到CSV文件
    csv_file = "conversation_list.csv"
    with open(csv_file, "w", encoding="utf-8") as f:
        f.write("号码,时间,内容\n")
        for item in all_items:
            # CSV转义处理
            name = item['name'].replace('"', '""') if item['name'] else ""
            time_val = item['time'].replace('"', '""') if item['time'] else ""
            content = item['content'].replace('"', '""') if item['content'] else ""
            f.write(f'"{name}","{time_val}","{content}"\n')
    
    print(f"\n完成! 共收集 {len(all_items)} 条记录")
    print(f"结果已导出到: {csv_file}")
    
    # 清理临时文件
    for file in os.listdir("temp_dumps"):
        os.remove(os.path.join("temp_dumps", file))
    os.rmdir("temp_dumps")

if __name__ == "__main__":
    main()