#############################################################################
# Используется для обновления библиотеки Переменная = Tag
# Написание переменных в файле адресов контроллера могут меняться, для поплнения библиотеки "my_library.json" используется этот скрпит 
#############################################################################

import pandas as pd
import json
import os
import glob # Добавляем для поиска файлов по маске

DB_FILE = 'my_library.json' # Файл-хранилище

def update_library():
    # 1. Загружаем существующую базу
    if os.path.exists(DB_FILE):
        with open(DB_FILE, 'r', encoding='utf-8') as f:
            library = json.load(f)
        print(f"Загружена база. Текущих записей: {len(library)}")
    else:
        library = {}
        print("Создается новая база.")

    # 2. Ищем все CSV файлы в текущей папке
    # Если в папке много лишних CSV, скрипт потратит время на их обработку
    csv_files = glob.glob("*.csv")
    
    if not csv_files:
        print("В папке не найдено ни одного .csv файла!")
        return

    print(f"Найдено файлов для обработки: {len(csv_files)}")
    total_new_count = 0

    # 3. Цикл по каждому найденному файлу
    for csv_input in csv_files:
        print(f"\nОбработка файла: {csv_input}")
        try:
            # Читаем CSV (encoding='cp1251' как в вашем оригинале)
            df = pd.read_csv(csv_input, sep=None, header=None, encoding='cp1251', engine='python')
            df = df.fillna('')
        except Exception as e:
            print(f"Ошибка чтения файла {csv_input}: {e}")
            continue

        file_new_count = 0
        
        # Обработка строк внутри файла
        for i, row in df.iterrows():
            # Пропускаем заголовок
            if i == 0 and str(row[0]).lower().startswith('reg'):
                continue

            if len(row) < 3:
                continue
                
            val_b = str(row[1]).strip() # Название
            val_c = str(row[2]).strip() # Тег

            # Очистка тега от звездочки
            # При разборе файла адресов контроллера, вставлял Тег с звездочкой в начале
            if val_c.startswith('*'):
                val_c = val_c[1:]

            # Пропускаем пустые теги
            if not val_c or val_c.lower() == 'nan':
                continue
            
            # Добавляем, если такого Названия еще нет в библиотеке
            if val_b not in library:
                library[val_b] = val_c
                file_new_count += 1
                print(f"  + Добавлено: {val_b} -> {val_c}")

        total_new_count += file_new_count
        print(f"Из файла {csv_input} добавлено записей: {file_new_count}")

    # 4. Сохранение итоговой базы один раз в конце
    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(library, f, ensure_ascii=False, indent=4)

    print("\n" + "=" * 30)
    print(f"ВСЕГО добавлено новых записей: {total_new_count}")
    print(f"ИТОГО в библиотеке после обновления: {len(library)}")
    print("=" * 30)

if __name__ == "__main__":
    update_library()
    input("\nНажмите Enter, чтобы закрыть...")
