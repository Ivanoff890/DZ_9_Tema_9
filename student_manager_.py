import csv
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker

# 1 Описание модели данных с использованием SQLAlchemy
Base = declarative_base()

class Student(Base):
    __tablename__ = 'students'

    id = Column(Integer, primary_key=True, autoincrement=True)
    last_name = Column(String, nullable=False)  # Фамилия
    first_name = Column(String, nullable=False)  # Имя
    faculty = Column(String, nullable=False)  # Факультет
    course = Column(String, nullable=False)  # Курс
    grade = Column(Integer, nullable=False)  # Оценка

    def __repr__(self):
        return f"<Student({self.last_name} {self.first_name}, {self.faculty}, {self.course}, {self.grade})>"


# 2 Класс для выполнения операций INSERT и SELECT
class StudentManager:
    def __init__(self, db_path='sqlite:///students.db'):
        self.engine = create_engine(db_path)
        Base.metadata.create_all(self.engine)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()

    def insert_student(self, last_name, first_name, faculty, course, grade):
        """INSERT операция для добавления студента"""
        student = Student(
            last_name=last_name,
            first_name=first_name,
            faculty=faculty,
            course=course,
            grade=grade
        )
        self.session.add(student)
        self.session.commit()
        return student

    def select_all_students(self):
        """SELECT операция для получения всех студентов"""
        return self.session.query(Student).all()

    # 3 Метод для заполнения модели данными из CSV-файла
    def load_from_csv(self, csv_file_path):
        """Загрузка данных из CSV файла с разделителем-запятой"""
        try:
            with open(csv_file_path, 'r', encoding='utf-8') as file:
                # Используем csv.reader с разделителем запятая
                csv_reader = csv.reader(file)

                students_count = 0
                skipped_lines = 0

                for line_num, row in enumerate(csv_reader, 1):
                    # Пропускаем пустые строки
                    if not row or not any(row):
                        continue

                    # Объединяем строку для отладки
                    line_content = ', '.join(row)

                    # Пропускаем заголовок
                    if line_num == 1 and ('Фамилия' in line_content or 'Имя' in line_content):
                        print("Пропущен заголовок")
                        continue

                    # Обрабатываем данные
                    if len(row) >= 5:
                        # Убираем лишние пробелы из каждого поля
                        last_name = row[0].strip()
                        first_name = row[1].strip()
                        faculty = row[2].strip()
                        course = row[3].strip()

                        # Преобразуем оценку в число
                        try:
                            grade = int(row[4].strip())
                        except ValueError:
                            print(f"Ошибка в оценке в строке {line_num}: {line_content}")
                            skipped_lines += 1
                            continue

                        # Проверяем, что все поля заполнены
                        if all([last_name, first_name, faculty, course]):
                            self.insert_student(
                                last_name=last_name,
                                first_name=first_name,
                                faculty=faculty,
                                course=course,
                                grade=grade
                            )
                            students_count += 1
                            print(f"Добавлен студент: {last_name} {first_name} - {faculty} - {course} - {grade}")
                        else:
                            print(f"Пропущена строка {line_num} (пустые поля): {line_content}")
                            skipped_lines += 1
                    else:
                      print(f"Пропущена строка {line_num} (недостаточно данных): {line_content}")
                      skipped_lines += 1

                print(f"Успешно загружено {students_count} записей из {csv_file_path}")
                if skipped_lines > 0:
                    print(f"Пропущено {skipped_lines} строк")

        except FileNotFoundError:
            print(f"Файл {csv_file_path} не найден")
        except Exception as e:
            print(f"Ошибка при загрузке данных: {e}")
            self.session.rollback()

    def close(self):
       """Закрытие сессии"""
       self.session.close()

        # Демонстрация работы (_Без неё, корректно работает код или нет_)
if __name__ == "__main__":
       # Создаем менеджер студентов
    manager = StudentManager()

    try:
                # Загрузка данных из CSV файла
        print("Начало загрузки данных из CSV файла...")
        manager.load_from_csv('students.csv')

         # Выводим информацию о загруженных данных
        all_students = manager.select_all_students()
        total_students = len(all_students)
        print(f"\nВсего студентов в базе: {total_students}")

           # Показываем первые 10 записей для проверки
        print("\nПервые 10 студентов в базе:")
        for i, student in enumerate(all_students[:10]):
            print(f"{i + 1}. {student.last_name} {student.first_name} - {student.faculty} - {student.course} - {student.grade}")

             # Статистика по факультетам
        faculties = {}
        for student in all_students:
            if student.faculty not in faculties:
                faculties[student.faculty] = 0
            faculties[student.faculty] += 1

        print(f"\nРаспределение по факультетам:")
        for faculty, count in sorted(faculties.items()):
            print(f"  {faculty}: {count} записей")

        # Статистика по курсам
        courses = set(student.course for student in all_students)
        print(f"\nУникальные курсы ({len(courses)}):")
        for course in sorted(courses)[:10]:  # Показываем первые 10 курсов
            print(f"  - {course}")

        if len(courses) > 10:
            print(f"  ... и еще {len(courses) - 10} курсов")

    except Exception as e:
        print(f"Ошибка: {e}")
    finally:
        manager.close()