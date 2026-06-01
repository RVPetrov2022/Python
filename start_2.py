import subprocess
import sys

# Список ваших файлов в нужном порядке
scripts = ["generate_map_adresses_3.py", "generate_config_all.py", "generate_error_2.py"]

for script in scripts:
    print(f"--- Запуск {script} ---")
    
    # Запускаем скрипт тем же интерпретатором Python, который запущен сейчас
    result = subprocess.run([sys.executable, script])
    
    # Если скрипт завершился с ошибкой, останавливаем цепочку
    if result.returncode != 0:
        print(f"Ошибка в {script}. Остановка выполнения.")
        break
    
    print(f"--- {script} успешно завершен ---\n")

print("Все задачи выполнены последовательно.")