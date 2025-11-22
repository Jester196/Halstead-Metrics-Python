import ast
import os
from typing import Dict, Set, List, Tuple
from collections import Counter
import math


class HalsteadAnalyzer:
    """Анализатор метрик Холстеда для Python кода"""
    
    # Операторы Python
    OPERATORS = {
        # Арифметические
        'Add', 'Sub', 'Mult', 'Div', 'FloorDiv', 'Mod', 'Pow',
        # Битовые
        'LShift', 'RShift', 'BitOr', 'BitXor', 'BitAnd',
        # Унарные
        'UAdd', 'USub', 'Not', 'Invert',
        # Сравнения
        'Eq', 'NotEq', 'Lt', 'LtE', 'Gt', 'GtE', 'Is', 'IsNot', 'In', 'NotIn',
        # Логические
        'And', 'Or',
        # Присваивание
        'Assign', 'AugAssign', 'AnnAssign',
        # Управляющие конструкции
        'If', 'For', 'While', 'With', 'Try', 'ExceptHandler',
        'FunctionDef', 'AsyncFunctionDef', 'ClassDef',
        'Return', 'Yield', 'YieldFrom', 'Raise', 'Break', 'Continue', 'Pass',
        # Другие
        'Call', 'Attribute', 'Subscript', 'Import', 'ImportFrom',
        'Lambda', 'ListComp', 'SetComp', 'DictComp', 'GeneratorExp',
    }
    
    def __init__(self):
        self.operators = Counter()
        self.operands = Counter()
        
    def analyze_file(self, filepath: str) -> None:
        """Анализирует один файл Python"""
        with open(filepath, 'r', encoding='utf-8') as f:
            code = f.read()
        
        try:
            tree = ast.parse(code)
            self._visit_node(tree)
        except SyntaxError as e:
            print(f"Ошибка синтаксиса в файле {filepath}: {e}")
    
    def analyze_files(self, filepaths: List[str]) -> None:
        """Анализирует несколько файлов Python"""
        for filepath in filepaths:
            if os.path.exists(filepath):
                print(f"Анализ файла: {filepath}")
                self.analyze_file(filepath)
            else:
                print(f"Файл не найден: {filepath}")
    
    def _visit_node(self, node: ast.AST) -> None:
        """Рекурсивно обходит AST дерево"""
        node_type = type(node).__name__
        
        # Подсчет операторов
        if node_type in self.OPERATORS:
            self.operators[node_type] += 1
        
        # Подсчет операндов (переменные, литералы, константы)
        if isinstance(node, ast.Name):
            self.operands[node.id] += 1
        elif isinstance(node, ast.Constant):
            self.operands[str(node.value)] += 1
        elif isinstance(node, (ast.Num, ast.Str)):  # Для старых версий Python
            self.operands[str(node.n if isinstance(node, ast.Num) else node.s)] += 1
        
        # Рекурсивный обход дочерних узлов
        for child in ast.iter_child_nodes(node):
            self._visit_node(child)
    
    def calculate_metrics(self) -> Dict[str, float]:
        """Вычисляет метрики Холстеда"""
        # n1 - количество уникальных операторов
        n1 = len(self.operators)
        # n2 - количество уникальных операндов
        n2 = len(self.operands)
        # N1 - общее количество операторов
        N1 = sum(self.operators.values())
        # N2 - общее количество операндов
        N2 = sum(self.operands.values())
        
        # Защита от деления на ноль
        if n1 == 0 or n2 == 0:
            return {
                'n1': n1, 'n2': n2, 'N1': N1, 'N2': N2,
                'vocabulary': 0, 'length': 0, 'volume': 0,
                'difficulty': 0, 'effort': 0, 'time': 0, 'bugs': 0
            }
        
        # Словарь программы (vocabulary)
        n = n1 + n2
        
        # Длина программы (length)
        N = N1 + N2
        
        # Объем программы (volume)
        V = N * math.log2(n) if n > 0 else 0
        
        # Сложность программы (difficulty)
        D = (n1 / 2) * (N2 / n2) if n2 > 0 else 0
        
        # Усилия программирования (effort)
        E = D * V
        
        # Время программирования в секундах (time)
        T = E / 18
        
        # Предполагаемое количество ошибок (bugs)
        B = V / 3000
        
        return {
            'n1': n1,
            'n2': n2,
            'N1': N1,
            'N2': N2,
            'vocabulary': n,
            'length': N,
            'volume': round(V, 2),
            'difficulty': round(D, 2),
            'effort': round(E, 2),
            'time': round(T, 2),
            'bugs': round(B, 4)
        }
    
    def print_report(self) -> None:
        """Выводит детальный отчет по метрикам"""
        metrics = self.calculate_metrics()
        
        print("\n" + "="*60)
        print("МЕТРИКИ ХОЛСТЕДА")
        print("="*60)
        
        print("\nБазовые метрики:")
        print(f"  n1 (уникальные операторы):     {metrics['n1']}")
        print(f"  n2 (уникальные операнды):       {metrics['n2']}")
        print(f"  N1 (всего операторов):          {metrics['N1']}")
        print(f"  N2 (всего операндов):           {metrics['N2']}")
        
        print("\nВычисляемые метрики:")
        print(f"  Словарь программы (n):          {metrics['vocabulary']}")
        print(f"  Длина программы (N):            {metrics['length']}")
        print(f"  Объем программы (V):            {metrics['volume']}")
        print(f"  Сложность программы (D):        {metrics['difficulty']}")
        print(f"  Усилия программирования (E):    {metrics['effort']}")
        print(f"  Время программирования (T):     {metrics['time']} сек")
        print(f"  Предполагаемое кол-во ошибок:   {metrics['bugs']}")
        
        print("\n" + "="*60)
        
        # Дополнительная статистика
        print("\nТоп-10 наиболее используемых операторов:")
        for op, count in self.operators.most_common(10):
            print(f"  {op}: {count}")
        
        print("\nТоп-10 наиболее используемых операндов:")
        for operand, count in self.operands.most_common(10):
            display = operand[:40] + "..." if len(operand) > 40 else operand
            print(f"  {display}: {count}")


def main():
    """Главная функция программы"""
    print("Калькулятор метрик Холстеда для Python")
    print("="*60)
    
    while True:
        print("\nВыберите режим:")
        print("1. Анализ одного файла")
        print("2. Анализ нескольких файлов")
        print("3. Анализ всех файлов в директории")
        print("0. Выход")
        
        choice = input("\nВаш выбор: ").strip()
        
        if choice == "0":
            print("Выход из программы.")
            break
        
        analyzer = HalsteadAnalyzer()
        
        if choice == "1":
            filepath = input("Введите путь к файлу: ").strip()
            if os.path.exists(filepath):
                analyzer.analyze_file(filepath)
                analyzer.print_report()
            else:
                print(f"Файл не найден: {filepath}")
        
        elif choice == "2":
            files_input = input("Введите пути к файлам через запятую: ").strip()
            filepaths = [f.strip() for f in files_input.split(',')]
            analyzer.analyze_files(filepaths)
            analyzer.print_report()
        
        elif choice == "3":
            directory = input("Введите путь к директории: ").strip()
            if os.path.isdir(directory):
                filepaths = []
                for root, dirs, files in os.walk(directory):
                    for file in files:
                        if file.endswith('.py'):
                            filepaths.append(os.path.join(root, file))
                
                if filepaths:
                    print(f"\nНайдено {len(filepaths)} Python файлов")
                    analyzer.analyze_files(filepaths)
                    analyzer.print_report()
                else:
                    print("Python файлы не найдены в указанной директории")
            else:
                print(f"Директория не найдена: {directory}")
        
        else:
            print("Неверный выбор. Попробуйте снова.")


if __name__ == "__main__":
    main()