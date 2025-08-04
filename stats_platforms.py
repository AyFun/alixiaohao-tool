def process_file(input_path, output_path):
    tag_counts = {}          # 存储【xxx】标记及其出现次数
    no_tag_lines = []        # 存储不包含标记的行内容
    required_string = ""     # 其他地方导出时可以填写小号号码以区分

    with open(input_path, 'r', encoding='utf-8', errors='ignore') as file:
        for line in file:
            # 检查是否包含
            if required_string and required_string not in line:
                continue
            
            # 查找第一个【xxx】标记
            start_idx = line.find("【")
            end_idx = line.find("】", start_idx + 1) if start_idx != -1 else -1
            
            if start_idx != -1 and end_idx != -1:
                # 提取第一个完整标记
                tag = line[start_idx:end_idx + 1]
                tag_counts[tag] = tag_counts.get(tag, 0) + 1
            else:
                # 记录不包含标记的行
                no_tag_lines.append(line.strip())
    
    # 按出现次数降序排序
    sorted_tags = sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)
    
    # 将结果写入输出文件
    with open(output_path, 'w', encoding='utf-8') as out_file:
        # 写入标记统计结果
        out_file.write("标记统计结果（按出现次数降序）:\n")
        for tag, count in sorted_tags:
            out_file.write(f"{tag}: {count}次\n")
        
        # 写入无标记行
        out_file.write("\n不包含标记的行:\n")
        for i, line in enumerate(no_tag_lines, 1):
            out_file.write(f"{i}. {line}\n")
    
    return sorted_tags, no_tag_lines

# 使用示例
if __name__ == "__main__":
    input_file = "conversation_list.csv"     # 输入文件路径
    output_file = "result.txt"    # 输出文件路径
    
    tags, lines_without_tags = process_file(input_file, output_file)
    
    print(f"处理完成！结果已保存到 {output_file}")
    print(f"共找到 {len(tags)} 种标记，{len(lines_without_tags)} 行无标记内容")