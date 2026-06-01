###########################################################################################
# Два скрипта в одном.
# Создаем файл с расширением .controller
# Создаем файл с расширением .visualisation
# Имя файлов visualisation и controller имеет вид ID-XXXX_000_000_000_000
###########################################################################################

import subprocess
import json
import re
import os
import sys
import tkinter as tk
import traceback


from tkinter import simpledialog, messagebox #способ получить данные от пользователя, не создавая сложные формы.
from datetime import datetime

def process_everything():
    # 1. Настройка путей
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)

    mapping_file = 'final_mapping.json'
    shablon_controller = 'shablon.controller'
    # Пытаемся найти шаблон визуализации
    shablon_visual = 'shablon.visualisation_v2' if os.path.exists('shablon.visualisation_v2') else 'shablon.visualisation'

    if not os.path.exists(mapping_file) or not os.path.exists(shablon_controller):
        messagebox.showerror("Ошибка", "Файлы JSON или шаблон контроллера не найдены!")
        return

    # 2. Графический ввод данных (из первого скрипта)
    root = tk.Tk()
    root.withdraw()

    fio = simpledialog.askstring("Автор", "Введите ваше ФИО:", initialvalue="Иванов И.И.")
    inst_addr = simpledialog.askstring("Адрес", "Введите Install_Address:", initialvalue="ул. Озерова д.32 корп.2")
    group_jk = simpledialog.askstring("Группа", "Введите Group:", initialvalue="ЖК Павлово ")
    db_id = simpledialog.askstring("ID", "Введите Database_ID:", initialvalue="6555")
    ip_addr = simpledialog.askstring("IP", "Введите IP адрес:", initialvalue="172.32.32.72")
    
    # Преобразование IP для имени файла
    #172.32.1.2 превратится в 172_032_001_002, что позволяет файлам правильно сортироваться в папке по алфавит
    try:
        parts = ip_addr.split('.')
        formatted_ip = "_".join([p.strip().zfill(3) for p in parts])
    except Exception:
        formatted_ip = ip_addr.replace('.', '_')
        print(traceback.format_exc()) # Выведет в консоль подробный путь ошибки
    default_filename = f"ID-{db_id.strip()}-{formatted_ip}"
    user_input = simpledialog.askstring("Имя файла", "Имя для сохранения (без расширения):", initialvalue=default_filename)
    
    if not user_input: return
    
    # Формируем имена выходных файлов
    base_name = user_input.replace('.controller', '').replace('.visualisation', '')
    output_controller = f"{base_name}.controller"
    output_visual = f"{base_name}.visualisation"

    try:
        # 3. Загрузка данных из JSON (общая для обоих этапов)
        with open(mapping_file, 'r', encoding='utf-8') as f:
            mapping_data = json.load(f)
        target_vars = set(mapping_data.keys())

        # ==========================================================
        # ЭТАП 1: ГЕНЕРАЦИЯ КОНТРОЛЛЕРА (из вашего первого кода)
        # ==========================================================
        with open(shablon_controller, 'r', encoding='utf-8') as f:
            c_lines = f.readlines()

        new_c_lines = []
        creation_date = datetime.now().strftime("%d.%m.%Y %H:%M")
        header = [
            f"# Файл создан: {creation_date}\n",
            f"# Автор: {fio}\n",
            "################################################################################\n",
            f"Install_Address: {inst_addr}\n",
            f"Group: {group_jk}\n",
            f"Database_ID: {db_id}\n",
            "\n",
            "Controller.Model: Transformer\n",
            "Controller.Driver: Modbus_TCP\n",
            "Controller.Addressing_shift: 0\n",
            f"Controller.Connection: {ip_addr}:502\n",
            "################################################################################\n\n"
        ]
        new_c_lines.extend(header)

        updated_count = 0
        for line in c_lines:
            if any(key in line for key in ["Install_Address:", "Group:", "Database_ID:", "Controller.Connection:"]):
                continue

            var_match = re.search(r"\*(\w+)", line)
            if var_match:
                var_name = var_match.group(1)
                if var_name in mapping_data:
                    new_val = str(mapping_data[var_name])
                    addr_match = re.search(r"(\*\w+\s+[\w\.]+\.)\d+", line)
                    if addr_match:
                        line = line.replace(addr_match.group(0), f"{addr_match.group(1)}{new_val}")
                        updated_count += 1
                elif not line.strip().startswith("#"):
                    line = "#" + line
            new_c_lines.append(line)

        with open(output_controller, 'w', encoding='utf-8') as f:
            f.writelines(new_c_lines)

        # ==========================================================
        # ЭТАП 2: ГЕНЕРАЦИЯ ВИЗУАЛИЗАЦИИ (из вашего второго кода)
        # ==========================================================
        if os.path.exists(shablon_visual):
            with open(shablon_visual, 'r', encoding='utf-8') as f:
                v_lines = f.readlines()

            # Регулярки для визуализации
            re_block_header = re.compile(r'section_(\d+)_block_(\d+)')
            re_rule_simple = re.compile(r'#?\s*Rule:\s+([A-Za-z0-9_]+)')
            re_rule_full = re.compile(r'(#?\s*Rule:\s+)([A-Za-z0-9_]+)\s+(\d+)\s+(\d+)\s+(\d+)')

            # Анализ структуры для сквозной нумерации
            structure = {}
            curr_s, curr_b = None, None
            for line in v_lines:
                b_match = re_block_header.search(line)
                if b_match:
                    curr_s, curr_b = int(b_match.group(1)), int(b_match.group(2))
                r_match = re_rule_simple.search(line)
                if r_match and r_match.group(1) in target_vars:
                    if curr_s not in structure: structure[curr_s] = {}
                    if curr_b not in structure[curr_s]: structure[curr_s][curr_b] = []
                    structure[curr_s][curr_b].append(r_match.group(1))

            # Создание карты перенумерации
            # Перенумеровывем секции, блоки и строки 
            # Если в секции нет ни одного блока с живыми переменными, мы его пропускаем. Нумерация сквозная по секциям и блокам.
            # В сеции может отсуствовать один или два блока.
            s_map = {lit_s: i for i, lit_s in enumerate(sorted(structure.keys()))}
            b_map = {ls: {lb: j for j, lb in enumerate(sorted(structure[ls].keys()))} for ls in structure}
            active_sections = set(structure.keys())

            final_v_lines = []
            c_ls, c_lb, v_idx, uncomment_compare = None, None, 0, False

            for line in v_lines:
                new_line = line
                b_match = re_block_header.search(line)
                if b_match:
                    c_ls, c_lb, v_idx = int(b_match.group(1)), int(b_match.group(2)), 0

                r_match = re_rule_full.search(line)
                if r_match and r_match.group(2) in target_vars:
                    ns, nb = s_map[c_ls], b_map[c_ls][c_lb]
                    suffix = line.split(r_match.group(5))[-1]
                    new_line = f"Rule: {r_match.group(2)} {ns} {nb} {v_idx}{suffix}"
                    v_idx += 1
                    uncomment_compare = True
                elif "Compare:" in line and uncomment_compare:
                    new_line = line.lstrip('#').lstrip()
                    uncomment_compare = False
                else:
                    uncomment_compare = False

                # Раскомментирование графиков и колонок (2, 3, 5, 7)
                for sid in [2, 3, 5, 7]:
                    if sid in active_sections:
                        if f"Plugin: Chart_{sid}" in line or f"section_{sid}_col_names" in line:
                            new_line = new_line.lstrip('#').lstrip()
                
                final_v_lines.append(new_line)

            with open(output_visual, 'w', encoding='utf-8') as f:
                f.writelines(final_v_lines)
            
            messagebox.showinfo("Успех", f"Файлы созданы:\n1. {output_controller}\n2. {output_visual}")
        else:
            messagebox.showwarning("Внимание", f"Контроллер создан, но шаблон визуализации {shablon_visual} не найден.")

    except Exception as e:
        messagebox.showerror("Ошибка", f"Произошел сбой при обработке: {e}")

if __name__ == "__main__":
    process_everything()
