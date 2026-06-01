import os
import glob
import re

def get_latest_controller():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    # Ищем файлы ID-*.controller
    search_path = os.path.join(current_dir, "ID-*.controller")
    files = glob.glob(search_path)
    if not files:
        print("Файлы ID-*.controller не найдены.")
        return None
    return max(files, key=os.path.getmtime)

def analyze_all_sections(file_path):
    print(f"Файл: {os.path.basename(file_path)}\n" + "="*50)
    
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    # Собираем данные по секциям 0-7
    # Храним кортеж: (название_из_заголовка, список_строк)
    sections_data = {i: {"name": f"section_{i}", "lines": []} for i in range(8)}
    current_idx = None

    for line in lines:
        clean_line = line.strip()
        if not clean_line: continue

        # Ищем section_N и текст рядом (например, Отопление или ГВС)
        match = re.search(r'section_([0-7])\s*(.*)', clean_line.lower())
        
        if match:
            current_idx = int(match.group(1))
            # Если в строке заголовка есть текст после section_N, запоминаем его
            extra_name = match.group(2).strip('# ').upper()
            if extra_name:
                sections_data[current_idx]["name"] = extra_name
            continue
        
        # Выход из режима записи при встрече других секций
        if current_idx is not None and re.search(r'section_[8-9]|section_col_names', clean_line.lower()):
            current_idx = None

        if current_idx is not None:
            # Игнорируем визуальные разделители из одних решеток
            if clean_line.replace('#', '').strip() != "":
                sections_data[current_idx]["lines"].append(clean_line)

    # Вывод результатов
    for i in range(8):
        sec = sections_data[i]
        data = sec["lines"]
        if not data: continue

        active = [l for l in data if not l.startswith('#')]
        # Фильтруем: только строки с Controller.Query
        commented = [l for l in data if l.startswith('#') and "Controller.Query" in l]

        # Условие: выводим секцию ТОЛЬКО если есть активные строки 
        # И одновременно есть что проверять (commented не пустой)
        if active and commented:
            print(f"\n-----------------------------------------")
            print(f"АНАЛИЗ СЕКЦИИ: {sec['name']}")
            print(f"-----------------------------------------")
            
            for c_line in commented:
                clean_val = c_line.lstrip('# ').strip()
                if clean_val:
                    print(f" ---> ПРОВЕРИТЬ: {clean_val}")


if __name__ == "__main__":
    latest_file = get_latest_controller()
    if latest_file:
        analyze_all_sections(latest_file)
