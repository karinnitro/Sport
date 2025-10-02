import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
import hashlib
from datetime import datetime
from PIL import Image, ImageTk
import random

class SportsComplexApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🏆 Спортивные комплексы района")
        self.root.geometry("1600x900")
        self.root.configure(bg='#2c3e50')
        
        # Центрирование окна на экране
        self.center_window()
        
        self.current_user = None
        self.is_admin = False
        self.user_fullname = ""
        
        # Стили
        self.setup_styles()
        self.setup_database()
        self.create_login_window()
    
    def center_window(self):
        """Центрирует окно на экране"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
        
    def setup_mousewheel_scroll(self, widget):
        """Настройка прокрутки колесиком мыши для виджета"""
        def on_mousewheel(event):
            widget.yview_scroll(int(-1 * (event.delta / 120)), "units")
        
        # Для Windows и MacOS
        widget.bind("<MouseWheel>", on_mousewheel)
        # Для Linux
        widget.bind("<Button-4>", lambda e: widget.yview_scroll(-1, "units"))
        widget.bind("<Button-5>", lambda e: widget.yview_scroll(1, "units"))
    
    def setup_scrollable_frame(self, parent):
        """Создает прокручиваемый фрейм с поддержкой колесика мыши"""
        # Создаем фрейм для скроллбара и контента
        container = tk.Frame(parent, bg=parent.cget('bg'))
        container.pack(fill=tk.BOTH, expand=True)
        
        # Создаем canvas и скроллбар
        canvas = tk.Canvas(container, bg=parent.cget('bg'), highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=parent.cget('bg'))
        
        # Настраиваем прокрутку
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Упаковываем элементы
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Настраиваем прокрутку колесиком мыши
        self.setup_mousewheel_scroll(canvas)
        
        return scrollable_frame

    def on_enter_pressed(self, event):
        """Обработчик нажатия клавиши Enter."""
        # Проверяем, какое окно активно и вызываем соответствующую функцию
        if hasattr(self, 'login_entry') and hasattr(self, 'password_entry'):
            # Если поля логина/пароля существуют, пытаемся войти
            self.login()

    def create_password_entry_with_toggle(self, parent):
        """Создает поле пароля с кнопкой показа/скрытия"""
        frame = tk.Frame(parent, bg='white')
        
        # Поле ввода пароля с кнопкой внутри
        self.password_entry = tk.Entry(frame, font=('Arial', 16), 
                                    show='•', bg='#ecf0f1', relief='flat', bd=2)
        self.password_entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, ipady=8)
        
        # Кнопка показа/скрытия пароля
        def toggle_password():
            if self.password_entry.cget('show') == '•':
                self.password_entry.config(show='')
                toggle_btn.config(text='🔒')
            else:
                self.password_entry.config(show='•')
                toggle_btn.config(text='🔓')
        
        toggle_btn = tk.Button(frame, text='🔓', font=('Arial', 12),
                            bg='#ecf0f1', relief='flat', bd=2,
                            command=toggle_password, width=3)
        toggle_btn.pack(side=tk.RIGHT, padx=(0, 0), fill=tk.Y)
        
        # Стилизация для единого вида
        frame.config(highlightbackground='#bdc3c7', highlightthickness=1)
        self.password_entry.config(highlightthickness=0)
        toggle_btn.config(highlightthickness=0)
        
        return frame

    
    def setup_styles(self):
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Настройка стилей
        self.style.configure('TFrame', background='#f8f9fa')
        self.style.configure('TLabel', background='#f8f9fa', foreground='#2c3e50', font=('Arial', 10))
        self.style.configure('TButton', font=('Arial', 10), padding=5)
        self.style.configure('Title.TLabel', font=('Arial', 24, 'bold'), foreground='#1e90ff')
        self.style.configure('Header.TLabel', font=('Arial', 18, 'bold'), foreground='#ff6b6b')
        self.style.configure('Card.TFrame', background='white', relief='raised', borderwidth=2)
    
    def setup_database(self):
        self.conn = sqlite3.connect('sports_complex.db', check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.create_tables_directly()
        self.add_sample_data()
        self.conn.commit()
    
    def create_tables_directly(self):
        tables = [
            """CREATE TABLE IF NOT EXISTS Пользователи (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                Логин TEXT UNIQUE NOT NULL,
                Пароль TEXT NOT NULL,
                Администратор INTEGER DEFAULT 0,
                ФИО TEXT NOT NULL,
                ЦветАватара TEXT DEFAULT '#1e90ff'
            )""",
            """CREATE TABLE IF NOT EXISTS Спортсмены (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ФИО TEXT NOT NULL,
                ДатаРождения TEXT NOT NULL,
                ВидСпорта TEXT NOT NULL,
                Разряд TEXT NOT NULL,
                Тренер TEXT NOT NULL,
                Телефон TEXT NOT NULL,
                Достижения TEXT DEFAULT ''
            )""",
            """CREATE TABLE IF NOT EXISTS Нормативы (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ВидСпорта TEXT NOT NULL,
                Разряд TEXT NOT NULL,
                Упражнение TEXT NOT NULL,
                МинЗначение REAL NOT NULL,
                МаксЗначение REAL NOT NULL,
                ЕдиницаИзмерения TEXT NOT NULL,
                Описание TEXT DEFAULT ''
            )""",
            """CREATE TABLE IF NOT EXISTS Соревнования (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                Название TEXT NOT NULL,
                Дата TEXT NOT NULL,
                Местоположение TEXT NOT NULL,
                ВидСпорта TEXT NOT NULL,
                Статус TEXT DEFAULT 'Запланировано',
                ПризовойФонд INTEGER DEFAULT 0,
                КоличествоУчастников INTEGER DEFAULT 0
            )""",
            """CREATE TABLE IF NOT EXISTS СпортивныеКомплексы (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                Название TEXT NOT NULL,
                Адрес TEXT NOT NULL,
                Телефон TEXT NOT NULL,
                Директор TEXT NOT NULL,
                Вместимость INTEGER NOT NULL,
                Удобства TEXT DEFAULT '',
                Рейтинг REAL DEFAULT 0.0
            )""",
            """CREATE TABLE IF NOT EXISTS Результаты (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ID_Спортсмена INTEGER NOT NULL,
                ID_Соревнования INTEGER NOT NULL,
                Упражнение TEXT NOT NULL,
                Результат REAL NOT NULL,
                ДатаРезультата TEXT NOT NULL,
                Место INTEGER DEFAULT 0,
                FOREIGN KEY (ID_Спортсмена) REFERENCES Спортсмены (id),
                FOREIGN KEY (ID_Соревнования) REFERENCES Соревнования (id)
            )""",
            """CREATE TABLE IF NOT EXISTS Новости (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                Заголовок TEXT NOT NULL,
                Содержание TEXT NOT NULL,
                ДатаПубликации TEXT NOT NULL,
                Автор TEXT NOT NULL,
                Категория TEXT DEFAULT 'Общие'
            )"""
        ]
        
        for table_sql in tables:
            try:
                self.cursor.execute(table_sql)
            except Exception as e:
                print(f"Ошибка создания таблицы: {e}")
    
    def add_sample_data(self):
        self.cursor.execute("SELECT COUNT(*) FROM Пользователи")
        if self.cursor.fetchone()[0] == 0:
            # Пользователи
            users = [
                ('admin', self.hash_password('admin123'), 1, 'Администратор ', '#ff4500'),
                ('user', self.hash_password('user123'), 0, ' Пользователь', '#1e90ff'),
                ('coach', self.hash_password('coach123'), 0, 'Тренер Иванов', '#32cd32')
            ]
            self.cursor.executemany("INSERT INTO Пользователи (Логин, Пароль, Администратор, ФИО, ЦветАватара) VALUES (?, ?, ?, ?, ?)", users)
            
            # Спортсмены
            athletes = [
                ('Иванов Петр Сергеевич', '2005-03-15', 'Плавание', 'КМС', 'Смирнов А.В.', '+79161234567', 'Чемпион области 2023, Призер России'),
                ('Петрова Анна Владимировна', '2006-07-22', 'Легкая атлетика', '1 разряд', 'Козлова М.И.', '+79169876543', 'Чемпионка города, Рекордсменка'),
                ('Сидоров Михаил Андреевич', '2004-11-30', 'Футбол', '2 разряд', 'Николаев С.П.', '+79167778899', 'Лучший бомбардир сезона'),
                ('Козлова Елена Дмитриевна', '2003-05-14', 'Гимнастика', 'МС', 'Орлова Т.В.', '+79165554433', 'Чемпионка России, Призер Европы'),
                ('Николаев Алексей Игоревич', '2005-12-08', 'Бокс', 'КМС', 'Петров В.С.', '+79163332211', 'Победитель турнира "Золотые перчатки"')
            ]
            self.cursor.executemany("INSERT INTO Спортсмены (ФИО, ДатаРождения, ВидСпорта, Разряд, Тренер, Телефон, Достижения) VALUES (?, ?, ?, ?, ?, ?, ?)", athletes)
            
            # Нормативы
            standards = [
                ('Плавание', 'КМС', '100м вольный стиль', 55.0, 60.0, 'сек', 'Плавание вольным стилем'),
                ('Легкая атлетика', '1 разряд', 'Бег 100м', 12.5, 13.5, 'сек', 'Спринтерский бег'),
                ('Футбол', '2 разряд', 'Бег 30м', 4.2, 4.8, 'сек', 'Скоростной бег'),
                ('Гимнастика', 'МС', 'Опорный прыжок', 9.5, 10.0, 'баллы', 'Техника и исполнение'),
                ('Бокс', 'КМС', 'Сила удара', 400, 500, 'кг', 'Тест на тяжелом мешке')
            ]
            self.cursor.executemany("INSERT INTO Нормативы (ВидСпорта, Разряд, Упражнение, МинЗначение, МаксЗначение, ЕдиницаИзмерения, Описание) VALUES (?, ?, ?, ?, ?, ?, ?)", standards)
            
            # Соревнования
            competitions = [
                ('Чемпионат района по плаванию', '2024-06-15', 'Бассейн "Волна"', 'Плавание', 'Запланировано', 50000, 25),
                ('Открытое первенство по легкой атлетике', '2024-07-20', 'Стадион "Олимп"', 'Легкая атлетика', 'Запланировано', 75000, 50),
                ('Кубок города по футболу', '2024-08-10', 'Стадион "Центральный"', 'Футбол', 'Запланировано', 100000, 16),
                ('Турнир по гимнастике "Весенняя грация"', '2024-05-20', 'Дворец спорта', 'Гимнастика', 'Завершено', 30000, 20),
                ('Боксерский турнир "Стальной характер"', '2024-09-05', 'Спорткомплекс "Юность"', 'Бокс', 'Запланировано', 45000, 32)
            ]
            self.cursor.executemany("INSERT INTO Соревнования (Название, Дата, Местоположение, ВидСпорта, Статус, ПризовойФонд, КоличествоУчастников) VALUES (?, ?, ?, ?, ?, ?, ?)", competitions)
            
            # Спорткомплексы
            complexes = [
                ('Спорткомплекс "Юность"', 'ул. Спортивная, 15', '+74951234567', 'Иванов П.С.', 500, 'Бассейн, зал, стадион, тренажеры', 4.8),
                ('Бассейн "Волна"', 'ул. Водная, 22', '+74959876543', 'Петрова А.В.', 200, '50м бассейн, сауна, джакузи', 4.9),
                ('Стадион "Олимп"', 'пр. Победы, 10', '+74957778899', 'Сидоров М.А.', 1000, 'Футбольное поле, беговые дорожки, трибуны', 4.7),
                ('Дворец спорта', 'ул. Центральная, 1', '+74956665544', 'Козлова Е.Д.', 800, 'Залы для единоборств, гимнастики, тренажеры', 4.9),
                ('Фитнес-центр "Энергия"', 'ул. Молодежная, 5', '+74953332211', 'Николаев А.И.', 300, 'Тренажеры, групповые занятия, бассейн', 4.6)
            ]
            self.cursor.executemany("INSERT INTO СпортивныеКомплексы (Название, Адрес, Телефон, Директор, Вместимость, Удобства, Рейтинг) VALUES (?, ?, ?, ?, ?, ?, ?)", complexes)
            
            # Результаты
            results = [
                (1, 1, '100м вольный стиль', 56.8, '2024-01-15', 1),
                (2, 2, 'Бег 100м', 12.8, '2024-01-20', 2),
                (3, 3, 'Бег 30м', 4.5, '2024-01-25', 1),
                (4, 4, 'Опорный прыжок', 9.7, '2024-02-01', 1),
                (5, 5, 'Сила удара', 480, '2024-02-05', 3),
                (1, 1, '200м комплекс', 125.3, '2024-02-10', 2),
                (2, 2, 'Прыжок в длину', 5.8, '2024-02-15', 1)
            ]
            self.cursor.executemany("INSERT INTO Результаты (ID_Спортсмена, ID_Соревнования, Упражнение, Результат, ДатаРезультата, Место) VALUES (?, ?, ?, ?, ?, ?)", results)
            
            # Новости
            news_items = [
                ('🏆 Открытие нового спортивного сезона 2024', 'Дорогие друзья! Приглашаем всех спортсменов и любителей спорта на торжественное открытие нового спортивного сезона, которое состоится 15 января 2024 года на стадион "Олимп". В программе: показательные выступления, мастер-классы от чемпионов и праздничный концерт. Не пропустите это грандиозное событие!', '2024-01-05', 'Администрация', 'События'),
                ('📊 Новые нормативы на 2024 год', 'Уважаемые тренеры и спортсмены! Сообщаем, что утверждены новые нормативы для всех видов спорта. С новыми требованиями можно ознакомиться в разделе "Нормативы". Все изменения вступают в силу с 1 февраля 2024 года.', '2024-01-03', 'Тренерский совет', 'Нормативы'),
                ('🔧 Ремонт бассейна "Волна"', 'С 10 по 20 января бассейн "Волна" будет закрыт на плановый технический ремонт и модернизацию оборудования. Приносим извинения за временные неудобства. После открытия вас ждут обновленные раздевалки и новое оборудование.', '2024-01-01', 'Администрация', 'Объявления'),
                ('👶 Набор в детские секции', 'Объявляется набор детей от 6 лет в секции: плавание, гимнастика, футбол, легкая атлетика, бокс. Профессиональные тренеры, современное оборудование, индивидуальный подход. Запись по телефону: +7(495)123-45-67', '2023-12-28', 'Тренерский отдел', 'Набор'),
                ('🎉 Победа наших пловцов на чемпионате', 'Наши спортсмены завоевали 5 золотых медалей на международном чемпионате по плаванию! Особо отличился Петр Иванов, установивший новый рекорд на дистанции 100м вольным стилем. Поздравляем тренеров и спортсменов с выдающимся результатом!', '2023-12-25', 'Пресс-служба', 'Достижения'),
                ('⭐ Новый фитнес-центр открылся в районе', 'Современный фитнес-центр "Энергия" открыл свои двери для всех желающих. Новейшее оборудование, бассейн, групповые занятия. Специальные условия для первых посетителей!', '2023-12-20', 'Администрация', 'Новости'),
                ('🏅 Итоги года: лучшие спортсмены 2023', 'Подведены итоги спортивного года. Лучшими признаны: Петр Иванов (плавание), Анна Петрова (легкая атлетика), Михаил Сидоров (футбол). Поздравляем победителей!', '2023-12-15', 'Пресс-служба', 'Награды')
            ]
            self.cursor.executemany("INSERT INTO Новости (Заголовок, Содержание, ДатаПубликации, Автор, Категория) VALUES (?, ?, ?, ?, ?)", news_items)
    
    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()
    
    def clear_window(self):
        """Очистка окна от всех виджетов"""
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def create_login_window(self):
        self.clear_window()
        
        # Главный фрейм
        main_frame = tk.Frame(self.root, bg="#C3D3C6")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Центральная панель
        center_frame = tk.Frame(main_frame, bg='white', relief='raised', bd=0)
        center_frame.place(relx=0.5, rely=0.5, anchor='center', width=1000, height=600)
        
        # Левая часть - форма входа
        left_frame = tk.Frame(center_frame, bg='white')
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=40, pady=40)
        
        # Заголовок
        tk.Label(left_frame, text=" ДОБРО ПОЖАЛОВАТЬ!", 
                font=('Georgia', 30, 'bold'), fg='#4D7952', bg='white').pack(pady=(40, 0))
        
        tk.Label(left_frame, text="Система управления спортивными комплексами", 
                font=('Georgia', 14), fg='#7f8c8d', bg='white').pack(pady=(0, 20))
        
       # Поля ввода
        input_frame = tk.Frame(left_frame, bg='white')
        input_frame.pack(fill=tk.X, pady=10)

        # Поле логина
        tk.Label(input_frame, text="Логин", font=('Georgia', 14), 
                fg='#2c3e50', bg='white').pack(anchor='w')

        # Фрейм для поля логина с рамкой
        login_frame = tk.Frame(input_frame, bg='white', highlightbackground='#bdc3c7', highlightthickness=1)
        login_frame.pack(fill=tk.X, pady=(5, 20))

        self.login_entry = tk.Entry(login_frame, font=('Arial', 14), 
                                bg='#ecf0f1', relief='flat', bd=2, highlightthickness=0)
        self.login_entry.pack(fill=tk.BOTH, expand=True, ipady=8)

        # Поле пароля
        tk.Label(input_frame, text="Пароль", font=('Georgia', 14), 
                fg='#2c3e50', bg='white').pack(anchor='w')

        # Создаем поле пароля с кнопкой показа/скрытия
        password_frame = self.create_password_entry_with_toggle(input_frame)
        password_frame.config(highlightbackground='#bdc3c7', highlightthickness=1)
        password_frame.pack(fill=tk.X, pady=(5, 20))

        # Обработка нажатия Enter
        self.login_entry.bind('<Return>', self.on_enter_pressed)
        self.password_entry.bind('<Return>', self.on_enter_pressed)

        # Кнопка входа
        
        login_btn = tk.Button(input_frame, text="ВОЙТИ", font=('Georgia', 14, 'bold'),
                            bg='#4D7952', fg='white', relief='flat', cursor='hand2',
                            command=self.login, padx=30, pady=15)
        login_btn.pack(pady=15)

        # Кнопка регистрации - такой же стиль как у кнопки ВОЙТИ
        register_btn = tk.Button(input_frame, text="РЕГИСТРАЦИЯ", font=('Georgia', 14, 'bold'),
                            bg='#4D7952', fg='white', relief='flat', cursor='hand2',
                            command=self.show_registration_window, padx=30, pady=15)
        register_btn.pack(pady=0)


        # Правая часть - изображение
        right_frame = tk.Frame(center_frame, bg='#4D7952')
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Текст на синем фоне
        tk.Label(right_frame, text="СПОРТИВНЫЕ \n КОМПЛЕКСЫ \n РАЙОНА", 
                font=('Georgia', 28, 'bold'), fg='white', bg='#4D7952').pack(pady=50)
        
        # Информация о системе
        info_text = """• Управление спортсменами
• Организация соревнований
• Учет нормативов
• Мониторинг результатов
• Аналитика и отчеты"""
        
        tk.Label(right_frame, text=info_text, font=('Georgia', 14), 
                fg='white', bg='#4D7952', justify=tk.LEFT).pack(pady=50)
    
    def show_registration_window(self):
        """Окно регистрации нового пользователя с возможностью просмотра/скрытия пароля"""
        reg_window = tk.Toplevel(self.root)
        reg_window.title("Регистрация")
        reg_window.geometry("500x550")
        reg_window.configure(bg='#ecf0f1')
        reg_window.transient(self.root)
        reg_window.grab_set()
        
        # Центрирование окна
        reg_window.update_idletasks()
        x = (self.root.winfo_screenwidth() - reg_window.winfo_width()) // 2
        y = (self.root.winfo_screenheight() - reg_window.winfo_height()) // 2
        reg_window.geometry(f"+{x}+{y}")
        
        # Заголовок
        tk.Label(reg_window, text="РЕГИСТРАЦИЯ", font=('Arial', 18, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').pack(pady=20)
        
        # Основной фрейм
        main_frame = tk.Frame(reg_window, bg='#ecf0f1')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=40, pady=20)
        
        # Переменные для формы
        login_var = tk.StringVar()
        password_var = tk.StringVar()
        confirm_password_var = tk.StringVar()
        fullname_var = tk.StringVar()
        
        # Функция для создания поля пароля с кнопкой показа/скрытия
        def create_password_entry(parent, textvariable):
            frame = tk.Frame(parent, bg='white', highlightbackground='#bdc3c7', highlightthickness=1)
            
            # Поле ввода пароля
            entry = tk.Entry(frame, textvariable=textvariable, font=('Arial', 11), 
                            show='•', bg='#ecf0f1', relief='flat', bd=2, highlightthickness=0)
            entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, ipady=5)
            
            # Кнопка показа/скрытия пароля
            def toggle_password(entry_widget, btn):
                if entry_widget.cget('show') == '•':
                    entry_widget.config(show='')
                    btn.config(text='🔒')
                else:
                    entry_widget.config(show='•')
                    btn.config(text='🔓')
            
            toggle_btn = tk.Button(frame, text='🔓', font=('Arial', 10),
                                bg='#ecf0f1', relief='flat', bd=2,
                                command=lambda: toggle_password(entry, toggle_btn), 
                                width=3, highlightthickness=0)
            toggle_btn.pack(side=tk.RIGHT, padx=(0, 0), fill=tk.Y)
            
            return frame, entry

        # Поля формы
        row = 0
        
        # ФИО
        tk.Label(main_frame, text="ФИО*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        fullname_entry = tk.Entry(main_frame, textvariable=fullname_var, font=('Arial', 11), 
                                width=30, bg='white', highlightbackground='#bdc3c7', 
                                highlightthickness=1, relief='flat', bd=0)
        fullname_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Логин
        tk.Label(main_frame, text="Логин*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        login_entry = tk.Entry(main_frame, textvariable=login_var, font=('Arial', 11), 
                            width=30, bg='white', highlightbackground='#bdc3c7', 
                            highlightthickness=1, relief='flat', bd=0)
        login_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Пароль
        tk.Label(main_frame, text="Пароль*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        password_frame, password_entry = create_password_entry(main_frame, password_var)
        password_entry.config(font=('Arial', 11))
        password_frame.grid(row=row, column=1, sticky='ew', pady=8)
        row += 1
        
        # Подтверждение пароля
        tk.Label(main_frame, text="Подтверждение пароля*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        confirm_password_frame, confirm_password_entry = create_password_entry(main_frame, confirm_password_var)
        confirm_password_entry.config(font=('Arial', 11))
        confirm_password_frame.grid(row=row, column=1, sticky='ew', pady=8)
        row += 1
        
        # Информация о требованиях к паролю
        requirements_label = tk.Label(main_frame, 
                                    text="• Пароль должен содержать минимум 4 символа\n• Рекомендуется использовать буквы и цифры",
                                    font=('Arial', 9), bg='#ecf0f1', fg='#7f8c8d', 
                                    justify=tk.LEFT)
        requirements_label.grid(row=row, column=0, columnspan=2, sticky='w', pady=(5, 15))
        row += 1
        
        # Кнопки
        button_frame = tk.Frame(main_frame, bg='#ecf0f1')
        button_frame.grid(row=row, column=0, columnspan=2, pady=30)
        
        def register_user():
            """Регистрация нового пользователя"""
            try:
                # Получение данных из полей
                fullname = fullname_var.get().strip()
                login = login_var.get().strip()
                password = password_var.get().strip()
                confirm_password = confirm_password_var.get().strip()
                
                # Валидация полей
                if not all([fullname, login, password, confirm_password]):
                    messagebox.showerror("Ошибка", "Пожалуйста, заполните все поля")
                    return
                
                if password != confirm_password:
                    messagebox.showerror("Ошибка", "Пароли не совпадают")
                    return
                
                if len(password) < 4:
                    messagebox.showerror("Ошибка", "Пароль должен содержать минимум 4 символа")
                    return
                
                # Проверка, не существует ли уже такой логин
                self.cursor.execute("SELECT COUNT(*) FROM Пользователи WHERE Логин = ?", (login,))
                if self.cursor.fetchone()[0] > 0:
                    messagebox.showerror("Ошибка", "Пользователь с таким логином уже существует")
                    return
                
                # Хеширование пароля
                hashed_password = self.hash_password(password)
                
                # Цвет аватара (случайный из предопределенных)
                avatar_colors = ['#176876', '#8BB4C7', '#4D7952', '#2E5532', '#293B2B']
                avatar_color = random.choice(avatar_colors)
                
                # Добавление пользователя в базу (Администратор = 0)
                self.cursor.execute("""
                    INSERT INTO Пользователи (Логин, Пароль, Администратор, ФИО, ЦветАватара)
                    VALUES (?, ?, ?, ?, ?)
                """, (login, hashed_password, 0, fullname, avatar_color))
                
                self.conn.commit()
                
                messagebox.showinfo("Успех", "Регистрация прошла успешно! Теперь вы можете войти в систему.")
                reg_window.destroy()
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Произошла ошибка при регистрации: {str(e)}")
        
        # Кнопка регистрации
        register_btn = tk.Button(button_frame, text="Зарегистрироваться", 
                            bg='#4D7952', fg='white', font=('Arial', 12, 'bold'),
                            command=register_user, padx=20, pady=10)
        register_btn.pack(side=tk.LEFT, padx=10)
        
        # Кнопка отмены
        cancel_btn = tk.Button(button_frame, text="Отмена", 
                            bg='#C3D3C6', fg='white', font=('Arial', 12, 'bold'),
                            command=reg_window.destroy, padx=20, pady=10)
        cancel_btn.pack(side=tk.LEFT, padx=10)
        
        # Настройка веса колонок для растягивания
        main_frame.columnconfigure(1, weight=1)
        
        # Фокус на первое поле
        fullname_entry.focus_set()
        
        # Обработка нажатия Enter для регистрации
        def on_enter(event):
            register_user()
        
        reg_window.bind('<Return>', on_enter)
        
        # Добавляем обработчики Enter для всех полей
        fullname_entry.bind('<Return>', lambda e: login_entry.focus_set())
        login_entry.bind('<Return>', lambda e: password_entry.focus_set())
        password_entry.bind('<Return>', lambda e: confirm_password_entry.focus_set())
        confirm_password_entry.bind('<Return>', on_enter)

    def login(self):
        login = self.login_entry.get()
        password = self.hash_password(self.password_entry.get())
        
        self.cursor.execute("SELECT * FROM Пользователи WHERE Логин = ? AND Пароль = ?", (login, password))
        user = self.cursor.fetchone()
        
        if user:
            self.current_user = user[1]  # Логин
            self.is_admin = user[3] == 1  # Администратор
            self.user_fullname = user[4]  # ФИО
            self.create_main_window()
        else:
            messagebox.showerror("Ошибка", "Неверный логин или пароль")
    
    def create_main_window(self):
        self.clear_window()
        # Главный контейнер
        main_container = tk.Frame(self.root, bg='#C3D3C6')
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Верхняя панель
        header = tk.Frame(main_container, bg='#C3D3C6', height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        # Логотип и название
        logo_frame = tk.Frame(header, bg='#C3D3C6')
        logo_frame.pack(side=tk.LEFT, padx=20)
        
        tk.Label(logo_frame, text="СпортКомплекс", font=('Georgia', 22, 'bold'), 
                bg='#C3D3C6', fg="#293B2B").pack(side=tk.LEFT, padx=10)
        
        # Информация пользователя
        user_frame = tk.Frame(header, bg='#C3D3C6')
        user_frame.pack(side=tk.RIGHT, padx=20)
        
        # Аватар пользователя
        avatar_color = '#176876'
        avatar = tk.Canvas(user_frame, width=40, height=40, bg='#C3D3C6', 
                        highlightthickness=0)
        avatar.create_oval(5, 5, 35, 35, fill=avatar_color)
        avatar.create_text(20, 20, text=self.user_fullname[0], 
                        font=('Arial', 16, 'bold'), fill='white')
        avatar.pack(side=tk.LEFT, padx=(0, 10))
        
        # Имя пользователя и кнопка выхода
        tk.Label(user_frame, text=self.user_fullname, font=('Arial', 12), 
                bg='#C3D3C6', fg='#4D7952').pack(side=tk.LEFT, padx=(0, 20))
        
        logout_btn = tk.Button(user_frame, text="Выйти", font=('Georgia', 10), 
                            bg='#176876', fg='white', relief='flat',
                            command=self.create_login_window)
        logout_btn.pack(side=tk.LEFT)
        
        # Боковая панель навигации
        sidebar = tk.Frame(main_container, bg='#C3D3C6', width=250)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)
        
        # Добавляем отступ сверху для кнопок навигации
        top_padding = tk.Frame(sidebar, bg='#C3D3C6', height=30)
        top_padding.pack(fill=tk.X)
        
        # Элементы навигации
        nav_items = [
            ("🏠 Главная", self.show_main_page),
            ("👤 Спортсмены", self.show_athletes),
            ("🏆 Соревнования", self.show_competitions),
            ("📊 Нормативы", self.show_standards),
            ("🏢 Комплексы", self.show_complexes),
            ("📈 Результаты", self.show_results),
            ("📰 Новости", self.show_news)
        ]
        
        # Список для хранения кнопок навигации
        self.nav_buttons = []
        
        for i, (text, command) in enumerate(nav_items):
            # Фрейм для каждой кнопки с отступами
            btn_container = tk.Frame(sidebar, bg='#C3D3C6', height=45)
            btn_container.pack(fill=tk.X, pady=3)
            btn_container.pack_propagate(False)
            
            # Создаем кнопку
            btn = tk.Button(btn_container, text=text, font=('Georgia', 14, 'bold'), 
                        bg='#C3D3C6', fg='#4D7952', relief='flat', 
                        anchor='w', padx=20,
                        command=lambda cmd=command, btn_id=i: self.nav_button_click(cmd, btn_id))
            btn.pack(fill=tk.BOTH, expand=True)
            
            # Сохраняем кнопку в список
            self.nav_buttons.append(btn)
            
            # Добавляем эффект при наведении
            def on_enter(e, btn=btn, btn_id=i):
                if btn_id != getattr(self, 'active_nav_id', -1):
                    btn.config(bg='#3D6B42', fg='white')
            
            def on_leave(e, btn=btn, btn_id=i):
                if btn_id != getattr(self, 'active_nav_id', -1):
                    btn.config(bg='#C3D3C6', fg='#4D7952')
            
            btn.bind("<Enter>", on_enter)
            btn.bind("<Leave>", on_leave)
        
        # Основная область контента
        self.content_area = tk.Frame(main_container, bg='#ecf0f1')
        self.content_area.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Устанавливаем первую кнопку как активную по умолчанию
        self.active_nav_id = 0
        self.nav_buttons[0].config(bg='#2E5532', fg='white')
        self.show_main_page()

    def nav_button_click(self, command, button_id):
        """Обработчик клика по кнопке навигации"""
        # Сбрасываем все кнопки к обычному состоянию
        for i, btn in enumerate(self.nav_buttons):
            btn.config(bg='#C3D3C6', fg='#4D7952', relief='flat')
        
        # Подсвечиваем активную кнопку
        self.nav_buttons[button_id].config(bg='#2E5532', fg='white')
        self.active_nav_id = button_id
        
        # Выполняем команду перехода
        command()
    
    def update_nav_highlight(self, button_id):
        """Обновляет подсветку кнопки навигации без выполнения команды"""
        # Сбрасываем стиль предыдущей активной кнопки
        if hasattr(self, 'active_nav_id'):
            for widget in self.root.winfo_children():
                if hasattr(widget, 'winfo_children'):
                    for child in widget.winfo_children():
                        if hasattr(child, 'winfo_children'):
                            for btn_container in child.winfo_children():
                                if hasattr(btn_container, 'winfo_children'):
                                    for btn in btn_container.winfo_children():
                                        if hasattr(btn, 'nav_id') and btn.nav_id == self.active_nav_id:
                                            btn.config(bg='#C3D3C6', fg='#4D7952', relief='flat')
        
        # Устанавливаем новый активный ID
        self.active_nav_id = button_id
        
        # Применяем стиль к новой активной кнопке
        for widget in self.root.winfo_children():
            if hasattr(widget, 'winfo_children'):
                for child in widget.winfo_children():
                    if hasattr(child, 'winfo_children'):
                        for btn_container in child.winfo_children():
                            if hasattr(btn_container, 'winfo_children'):
                                for btn in btn_container.winfo_children():
                                    if hasattr(btn, 'nav_id') and btn.nav_id == button_id:
                                        btn.config(bg='#2E5532', fg='white', relief='sunken')

    def show_main_page(self):
        self.clear_content_area()
        
        # Создаем прокручиваемую область для всей главной страницы
        scroll_container = tk.Frame(self.content_area, bg='#ecf0f1')
        scroll_container.pack(fill=tk.BOTH, expand=True)
        
        # Создаем canvas и скроллбар для всей страницы
        canvas = tk.Canvas(scroll_container, bg='#ecf0f1', highlightthickness=0)
        scrollbar = ttk.Scrollbar(scroll_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#ecf0f1')
        
        # Настраиваем прокрутку
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=canvas.winfo_width())
        
        def configure_canvas(event):
            canvas.itemconfig(canvas_window, width=event.width)
        
        canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.bind('<Configure>', configure_canvas)
        
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Упаковываем элементы
        canvas.pack(side="left", fill="both", expand=True, padx=(0, 5))
        scrollbar.pack(side="right", fill="y")
        
        # Настраиваем прокрутку колесиком мыши
        self.setup_mousewheel_scroll(canvas)
        
        # === ЗАГОЛОВОК С ПРИВЕТСТВИЕМ ===
        header_frame = tk.Frame(scrollable_frame, bg='#4D7952')
        header_frame.pack(fill=tk.X, padx=20, pady=20)
        
        # Градиентный эффект с помощью двух цветов
        header_content = tk.Frame(header_frame, bg='#4D7952')
        header_content.pack(fill=tk.X, padx=30, pady=30)
        
        # Приветствие пользователя
        welcome_text = f"Добро пожаловать, {self.user_fullname}!" if self.user_fullname else "Добро пожаловать!"
        tk.Label(header_content, text=welcome_text, 
                font=('Georgia', 32, 'bold'), bg='#4D7952', fg='white').pack(anchor='w')
        
        # === СТАТИСТИКА В РЕАЛЬНОМ ВРЕМЕНИ ===
        stats_frame = tk.Frame(scrollable_frame, bg='#ecf0f1')
        stats_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(stats_frame, text="Статистика системы", 
                font=('Arial', 20, 'bold'), bg='#ecf0f1', fg='#2c3e50').pack(anchor='w', pady=(0, 15))
        
        # Получаем реальные данные из БД
        self.cursor.execute("SELECT COUNT(*) FROM Спортсмены")
        athletes_count = self.cursor.fetchone()[0]
        
        self.cursor.execute("SELECT COUNT(*) FROM Соревнования")
        competitions_count = self.cursor.fetchone()[0]
        
        self.cursor.execute("SELECT COUNT(*) FROM Нормативы")
        standards_count = self.cursor.fetchone()[0]
        
        self.cursor.execute("SELECT COUNT(*) FROM СпортивныеКомплексы")
        complexes_count = self.cursor.fetchone()[0]
        
        self.cursor.execute("SELECT COUNT(*) FROM Результаты")
        results_count = self.cursor.fetchone()[0]
        
        self.cursor.execute("SELECT COUNT(*) FROM Новости")
        news_count = self.cursor.fetchone()[0]
        
        stats_data = [
            ("Спортсмены", athletes_count, "#176876", "🏃"),
            ("Соревнования", competitions_count, "#8BB4C7", "🎯"),
            ("Нормативы", standards_count, "#176876", "📊"),
            ("Комплексы", complexes_count, "#8BB4C7", "⚽"),
            ("Результаты", results_count, "#176876", "🥇"),
            ("Новости", news_count, "#8BB4C7", "📝")
        ]
        
        # Сетка для статистики
        stats_grid = tk.Frame(stats_frame, bg='#ecf0f1')
        stats_grid.pack(fill=tk.X)
        
        for i, (title, value, color, icon) in enumerate(stats_data):
            # Карточка статистики
            stat_card = tk.Frame(stats_grid, bg='white', relief='raised', bd=2)
            stat_card.grid(row=i//3, column=i%3, padx=8, pady=8, sticky='nsew', ipadx=15, ipady=20)
            
            # Верхняя цветная полоса
            color_bar = tk.Frame(stat_card, bg=color, height=4)
            color_bar.pack(fill=tk.X, pady=(0, 10))
            
            # Иконка и значение
            icon_value_frame = tk.Frame(stat_card, bg='white')
            icon_value_frame.pack(pady=5)
            
            tk.Label(icon_value_frame, text=icon, font=('Arial', 24), 
                    bg='white', fg=color).pack(side=tk.LEFT, padx=(0, 10))
            
            tk.Label(icon_value_frame, text=str(value), font=('Arial', 28, 'bold'), 
                    bg='white', fg=color).pack(side=tk.LEFT)
            
            # Название
            tk.Label(stat_card, text=title, font=('Arial', 12, 'bold'), 
                    bg='white', fg='#34495e').pack()
            
            # Настройка веса колонок
            stats_grid.columnconfigure(i%3, weight=1)
            stats_grid.rowconfigure(i//3, weight=1)
        
        # === БЫСТРЫЕ ДЕЙСТВИЯ (ТОЛЬКО ДЛЯ АДМИНА) ===
        if self.is_admin:
            actions_frame = tk.Frame(scrollable_frame, bg='#ecf0f1')
            actions_frame.pack(fill=tk.X, padx=20, pady=20)
            
            tk.Label(actions_frame, text="Быстрые действия", 
                    font=('Arial', 20, 'bold'), bg='#ecf0f1', fg='#2c3e50').pack(anchor='w', pady=(0, 15))
            
            actions_grid = tk.Frame(actions_frame, bg='#ecf0f1')
            actions_grid.pack(fill=tk.X)
            
            quick_actions = [
                ("➕ Добавить спортсмена", self.show_athletes, "#176876"),
                ("Создать соревнование", self.show_competitions, "#8BB4C7"),
                ("Добавить норматив", self.show_standards, "#176876"),
                ("Опубликовать новость", self.show_news, "#8BB4C7")
            ]
            
            for i, (text, command, color) in enumerate(quick_actions):
                action_btn = tk.Button(actions_grid, text=text, font=('Arial', 12, 'bold'),
                                    bg=color, fg='white', relief='raised', bd=2,
                                    command=command, padx=20, pady=12, cursor='hand2')
                action_btn.grid(row=0, column=i, padx=8, pady=5, sticky='ew')
                actions_grid.columnconfigure(i, weight=1)
                
                # Эффект при наведении
                def on_enter(e, btn=action_btn, col=color):
                    btn.config(bg=self.adjust_color(col, 20))
                
                def on_leave(e, btn=action_btn, col=color):
                    btn.config(bg=col)
                
                action_btn.bind("<Enter>", on_enter)
                action_btn.bind("<Leave>", on_leave)
        
        # === ПОСЛЕДНИЕ НОВОСТИ ===
        news_frame = tk.Frame(scrollable_frame, bg='#ecf0f1')
        news_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Заголовок новостей с кнопкой "Все новости"
        news_header = tk.Frame(news_frame, bg='#ecf0f1')
        news_header.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(news_header, text="Последние новости", 
                font=('Arial', 20, 'bold'), bg='#ecf0f1', fg='#2c3e50').pack(side=tk.LEFT)
        
        all_news_btn = tk.Button(news_header, text="Все новости →", 
                                font=('Arial', 11, 'bold'), bg='#8BB4C7', fg='white',
                                command=self.show_news, padx=15, pady=5)
        all_news_btn.pack(side=tk.RIGHT)
        
        # Получение последних новостей из БД
        self.cursor.execute("""
            SELECT Заголовок, Содержание, ДатаПубликации, Автор, Категория 
            FROM Новости 
            ORDER BY ДатаПубликации DESC 
            LIMIT 4
        """)
        news = self.cursor.fetchall()
        
        if news:
            # Сетка для новостей (2 колонки)
            news_grid = tk.Frame(news_frame, bg='#ecf0f1')
            news_grid.pack(fill=tk.BOTH, expand=True)
            
            for i, (title, content, date, author, category) in enumerate(news):
                # Цвета для категорий
                category_colors = {
                    'События': '#176876',
                    'Нормативы': '#8BB4C7', 
                    'Объявления': '#2E5532',
                    'Набор': '#8BB4C7',
                    'Достижения': '#176876',
                    'Новости': '#8BB4C7',
                    'Награды': '#176876',
                    'Общие': '#8BB4C7'
                }
                category_color = category_colors.get(category, '#8BB4C7')
                
                # Карточка новости
                news_card = tk.Frame(news_grid, bg='white', relief='raised', bd=2)
                news_card.grid(row=i//2, column=i%2, padx=8, pady=8, sticky='nsew', ipadx=15, ipady=15)
                
                # Верхняя полоса с цветом категории
                category_bar = tk.Frame(news_card, bg=category_color, height=4)
                category_bar.pack(fill=tk.X, pady=(0, 10))
                
                # Заголовок
                title_label = tk.Label(news_card, text=title, font=('Arial', 14, 'bold'), 
                                    bg='white', fg='#2c3e50', wraplength=350, justify='left')
                title_label.pack(anchor='w', pady=(0, 8))
                
                # Содержание (укороченное)
                content_short = content[:150] + "..." if len(content) > 150 else content
                content_label = tk.Label(news_card, text=content_short, font=('Arial', 12, 'bold'), 
                                    bg='white', fg='#7f8c8d', wraplength=350, justify='left')
                content_label.pack(anchor='w', pady=(0, 10))
                
                # Мета-информация
                meta_frame = tk.Frame(news_card, bg='white')
                meta_frame.pack(fill=tk.X, pady=(5, 0))
                
                tk.Label(meta_frame, text=f"📅 {date}", font=('Arial', 9), 
                        bg='white', fg='#95a5a6').pack(side=tk.LEFT)
                
                tk.Label(meta_frame, text=f"👤 {author}", font=('Arial', 9), 
                        bg='white', fg='#95a5a6').pack(side=tk.LEFT, padx=(10, 0))
                
                # Бейдж категории
                category_badge = tk.Label(meta_frame, text=category, font=('Arial', 9, 'bold'),
                                    bg=category_color, fg='white', padx=6, pady=1)
                category_badge.pack(side=tk.RIGHT)
                
                # Настройка веса строк и колонок
                news_grid.columnconfigure(i%2, weight=1)
                news_grid.rowconfigure(i//2, weight=1)
        else:
            # Если новостей нет
            empty_news = tk.Frame(news_frame, bg='#ecf0f1', height=150)
            empty_news.pack(fill=tk.X, pady=20)
            empty_news.pack_propagate(False)
            
            tk.Label(empty_news, text="📝 Новостей пока нет", 
                    font=('Arial', 16, 'bold'), bg='#ecf0f1', fg='#bdc3c7').pack(expand=True)
            tk.Label(empty_news, text="Будьте первым, кто добавит новость!", 
                    font=('Arial', 12), bg='#ecf0f1', fg='#95a5a6').pack()

        # === СИСТЕМНАЯ ИНФОРМАЦИЯ ===
        system_frame = tk.Frame(scrollable_frame, bg='#2c3e50')
        system_frame.pack(fill=tk.X, padx=20, pady=20)
        
        system_content = tk.Frame(system_frame, bg='#2c3e50')
        system_content.pack(fill=tk.X, padx=20, pady=15)
        
        # Левая часть - информация о системе
        left_system = tk.Frame(system_content, bg='#2c3e50')
        left_system.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        tk.Label(left_system, text="🏆 Спортивные Комплексы", 
                font=('Arial', 16, 'bold'), bg='#2c3e50', fg='white').pack(anchor='w')
        tk.Label(left_system, text="Система управления спортивными объектами", 
                font=('Arial', 11), bg='#2c3e50', fg='#bdc3c7').pack(anchor='w', pady=(2, 0))
        
        # Правая часть - статистика использования
        right_system = tk.Frame(system_content, bg='#2c3e50')
        right_system.pack(side=tk.RIGHT)
        
        current_time = datetime.now().strftime("%d.%m.%Y %H:%M")
        user_type = "Администратор" if self.is_admin else "Пользователь"
        
        tk.Label(right_system, text=f"🕐 {current_time}", 
                font=('Arial', 10), bg='#2c3e50', fg='#ecf0f1').pack(anchor='e')
        tk.Label(right_system, text=f"👤 {user_type}", 
                font=('Arial', 10), bg='#2c3e50', fg='#ecf0f1').pack(anchor='e', pady=(2, 0))

    def adjust_color(self, color, factor):
        """Осветляет цвет на указанный фактор"""
        try:
            # Конвертируем hex в RGB
            rgb = tuple(int(color[i:i+2], 16) for i in (1, 3, 5))
            # Осветляем
            new_rgb = tuple(min(255, c + factor) for c in rgb)
            # Конвертируем обратно в hex
            return f"#{new_rgb[0]:02x}{new_rgb[1]:02x}{new_rgb[2]:02x}"
        except:
            return color
    
    def show_athletes(self):
        self.clear_content_area()
        
        # Заголовок с спортивным оформлением
        header_frame = tk.Frame(self.content_area, bg='#ecf0f1')
        header_frame.pack(fill=tk.X, padx=20, pady=20)
        
        # Спортивный фон для заголовка
        title_bg = tk.Frame(header_frame, bg='#4D7952', height=60)
        title_bg.pack(fill=tk.X)
        title_bg.pack_propagate(False)
        
        tk.Label(title_bg, text=" СПОРТСМЕНЫ", 
                font=('Arial', 28, 'bold'), bg='#4D7952', fg='white').pack(anchor='center', pady=15)
        
        # Фрейм для кнопок админа (ПОД заголовком)
        admin_buttons_frame = tk.Frame(header_frame, bg='#ecf0f1')
        admin_buttons_frame.pack(fill=tk.X, pady=(20, 0))  # Отступ сверху 20px

        # Кнопки для админа
        if self.is_admin:
            btn_frame = tk.Frame(header_frame, bg='#ecf0f1')
            btn_frame.pack(side=tk.RIGHT)
            
            add_btn = tk.Button(btn_frame, text="➕ Добавить спортсмена", 
                            bg='#176876', fg='white', font=('Arial', 12, 'bold'),
                            command=self.add_athlete, padx=15, pady=8)
            add_btn.pack(side=tk.LEFT, padx=5)
            
            refresh_btn = tk.Button(btn_frame, text=" Обновить", 
                                bg='#8BB4C7', fg='white', font=('Arial', 12, 'bold'),
                                command=self.show_athletes, padx=15, pady=8)
            refresh_btn.pack(side=tk.LEFT, padx=5)
        
        # Создаем прокручиваемую область для карточек спортсменов
        scroll_container = tk.Frame(self.content_area, bg='#ecf0f1')
        scroll_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Создаем canvas и скроллбар
        canvas = tk.Canvas(scroll_container, bg='#ecf0f1', highlightthickness=0)
        scrollbar = ttk.Scrollbar(scroll_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#ecf0f1')
        
        # Настраиваем прокрутку
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        # ВАЖНО: Указываем ширину окна для растягивания на всю ширину
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=canvas.winfo_width())
        
        # Обновляем ширину при изменении размера окна
        def configure_canvas(event):
            canvas.itemconfig(canvas_window, width=event.width)
        
        canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.bind('<Configure>', configure_canvas)
        
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Упаковываем элементы
        canvas.pack(side="left", fill="both", expand=True, padx=(0, 10))
        scrollbar.pack(side="right", fill="y")
        
        # Настраиваем прокрутку колесиком мыши
        self.setup_mousewheel_scroll(canvas)
        
        # Карточки спортсменов с спортивным дизайном
        self.cursor.execute("SELECT id, ФИО, ДатаРождения, ВидСпорта, Разряд, Тренер, Телефон, Достижения FROM Спортсмены")
        athletes = self.cursor.fetchall()
        
        # Цвета для разных видов спорта
        sport_colors = {
            'Плавание': '#176876',
            'Легкая атлетика': '#8BB4C7',
            'Футбол': '#176876',
            'Гимнастика': '#8BB4C7',
            'Бокс': '#176876',
            'Баскетбол': '#8BB4C7',
            'Волейбол': '#176876',
            'Теннис': '#8BB4C7',
            'default': '#176876'
        }
        
        for athlete in athletes:
            sport_color = sport_colors.get(athlete[3], sport_colors['default'])
            
            # Карточка на всю ширину
            card = tk.Frame(scrollable_frame, bg='white', relief='raised', bd=2)
            card.pack(fill=tk.X, pady=8, padx=0, ipadx=20, ipady=15)
            
            # Верхняя полоса с цветом вида спорта
            sport_bar = tk.Frame(card, bg=sport_color, height=5)
            sport_bar.pack(fill=tk.X, pady=(0, 10))
            
            # Заголовок и ID
            title_frame = tk.Frame(card, bg='white')
            title_frame.pack(fill=tk.X, padx=20)
            
            tk.Label(title_frame, text=athlete[1], font=('Arial', 18, 'bold'), 
                    bg='white', fg='#2c3e50').pack(side=tk.LEFT)
            
            # Бейдж с видом спорта
            sport_badge = tk.Label(title_frame, text=athlete[3], font=('Arial', 10, 'bold'),
                                bg=sport_color, fg='white', padx=10, pady=2)
            sport_badge.pack(side=tk.RIGHT, padx=5)
            
            tk.Label(title_frame, text=f"ID: {athlete[0]}", font=('Arial', 12), 
                    bg='white', fg="#ffffff").pack(side=tk.RIGHT, padx=10)
            
            # Основная информация
            info_frame = tk.Frame(card, bg='white')
            info_frame.pack(fill=tk.X, pady=10, padx=20)
            
            # Левая колонка
            left_info = tk.Frame(info_frame, bg='white')
            left_info.pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            info_left = [
                ("🎯 Вид спорта", athlete[3]),
                ("🏅 Разряд", athlete[4]),
                ("👨‍🏫 Тренер", athlete[5])
            ]
            
            for icon, text in info_left:
                row = tk.Frame(left_info, bg='white')
                row.pack(fill=tk.X, pady=2)
                tk.Label(row, text=icon, font=('Arial', 12), bg='white').pack(side=tk.LEFT)
                tk.Label(row, text=text, font=('Arial', 12, 'bold'), bg='white', fg='#7f8c8d').pack(side=tk.LEFT, padx=(5, 0))
            
            # Правая колонка
            right_info = tk.Frame(info_frame, bg='white')
            right_info.pack(side=tk.RIGHT, fill=tk.X, expand=True)
            
            info_right = [
                ("📞 Телефон", athlete[6]),
                ("📅 Дата рождения", athlete[2])
            ]
            
            for icon, text in info_right:
                row = tk.Frame(right_info, bg='white')
                row.pack(fill=tk.X, pady=2)
                tk.Label(row, text=icon, font=('Arial', 12), bg='white').pack(side=tk.LEFT)
                tk.Label(row, text=text, font=('Arial', 12, 'bold'), bg='white', fg='#7f8c8d').pack(side=tk.LEFT, padx=(5, 0))
            
            # Разделительная линия
            separator = tk.Frame(card, bg='#ecf0f1', height=1)
            separator.pack(fill=tk.X, pady=10, padx=20)
            
            # Достижения - полная ширина без ограничений
            # Достижения - полная ширина без ограничений
            if athlete[7]:
                achievements_frame = tk.Frame(card, bg='#E0E1E3', relief='solid', bd=1)
                achievements_frame.pack(fill=tk.X, pady=(0, 10), padx=20, ipadx=10, ipady=5)
                
                tk.Label(achievements_frame, text="🏆 Достижения:", 
                        font=('Arial', 11, 'bold'), bg='#E0E1E3', fg="#000000").pack(anchor='w', padx=10, pady=5)
                
                # Достижения выровнены по левому краю
                achievements_text = athlete[7]
                achievements_label = tk.Label(achievements_frame, text=achievements_text, 
                        font=('Arial', 12, 'bold'), bg='#E0E1E3', fg="#000000", 
                        justify='left', anchor='w',  # anchor='w' для выравнивания по левому краю
                        wraplength=1400)
                achievements_label.pack(anchor='w', padx=10, pady=(0, 5))  # Убрал fill='x'
            
            # Кнопки действий
            if self.is_admin:
                action_frame = tk.Frame(card, bg='white')
                action_frame.pack(fill=tk.X, pady=(0, 5), padx=20)
                
                edit_btn = tk.Button(action_frame, text="Редактировать", 
                                    bg='#8BB4C7', fg='white', font=('Arial', 12, 'bold'),
                                    command=lambda id=athlete[0]: self.edit_athlete(id),
                                    padx=15, pady=5)
                edit_btn.pack(side=tk.RIGHT, padx=5)
                
                delete_btn = tk.Button(action_frame, text="Удалить", 
                                    bg='#176876', fg='white', font=('Arial', 12, 'bold'),
                                    command=lambda id=athlete[0]: self.delete_athlete(id),
                                    padx=15, pady=5)
                delete_btn.pack(side=tk.RIGHT, padx=5)
        
        # Если спортсменов нет, показываем сообщение
        if not athletes:
            empty_frame = tk.Frame(scrollable_frame, bg='#ecf0f1', height=200)
            empty_frame.pack(fill=tk.BOTH, expand=True)
            empty_frame.pack_propagate(False)
            
            tk.Label(empty_frame, text="🏃‍♂️ Нет спортсменов", 
                    font=('Arial', 24, 'bold'), bg='#ecf0f1', fg='#bdc3c7').pack(expand=True)
            tk.Label(empty_frame, text="Нажмите 'Добавить спортсмена' чтобы создать первого спортсмена", 
                    font=('Arial', 14), bg='#ecf0f1', fg='#95a5a6').pack()
    
    def add_athlete(self):
        """Добавление нового спортсмена"""
        self.athlete_form_window("Добавить спортсмена", None)
    
    def edit_athlete(self, athlete_id):
        """Редактирование существующего спортсмена"""
        self.athlete_form_window("Редактировать спортсмена", athlete_id)
    
    def athlete_form_window(self, title, athlete_id=None):
        """Окно формы для добавления/редактирования спортсмена"""
        form_window = tk.Toplevel(self.root)
        form_window.title(title)
        form_window.geometry("550x650")  # Увеличил высоту для лучшего отображения
        form_window.configure(bg='#ecf0f1')
        form_window.transient(self.root)
        form_window.grab_set()
        
        # Центрирование окна
        form_window.update_idletasks()
        x = (self.root.winfo_screenwidth() - form_window.winfo_width()) // 2
        y = (self.root.winfo_screenheight() - form_window.winfo_height()) // 2
        form_window.geometry(f"+{x}+{y}")
        
        # Заголовок
        tk.Label(form_window, text=title, font=('Arial', 18, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').pack(pady=20)
        
        # Прокручиваемый фрейм для формы
        canvas = tk.Canvas(form_window, bg='#ecf0f1', highlightthickness=0)
        scrollbar = ttk.Scrollbar(form_window, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#ecf0f1')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=20)
        scrollbar.pack(side="right", fill="y")
        
        # Основной фрейм внутри прокручиваемой области
        main_frame = tk.Frame(scrollable_frame, bg='#ecf0f1')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10)
        
        # Переменные для формы
        full_name_var = tk.StringVar()
        birth_date_var = tk.StringVar()
        sport_type_var = tk.StringVar()
        rank_var = tk.StringVar()
        coach_var = tk.StringVar()
        phone_var = tk.StringVar()
        achievements_var = tk.StringVar()
        
        # Если редактирование, загружаем данные
        if athlete_id:
            self.cursor.execute("SELECT * FROM Спортсмены WHERE id = ?", (athlete_id,))
            athlete = self.cursor.fetchone()
            if athlete:
                full_name_var.set(athlete[1])
                birth_date_var.set(athlete[2])
                sport_type_var.set(athlete[3])
                rank_var.set(athlete[4])
                coach_var.set(athlete[5])
                phone_var.set(athlete[6])
                achievements_var.set(athlete[7] if athlete[7] else "")
        
        # Список видов спорта для выпадающего списка
        sport_types = ["Плавание", "Легкая атлетика", "Футбол", "Гимнастика", "Бокс", "Баскетбол", "Волейбол", "Теннис"]
        ranks = ["Новичок", "3 юношеский", "2 юношеский", "1 юношеский", "3 взрослый", "2 взрослый", "1 взрослый", "КМС", "МС", "МСМК"]
        
        # Поля формы
        row = 0
        
        # ФИО
        tk.Label(main_frame, text="ФИО*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        full_name_entry = tk.Entry(main_frame, textvariable=full_name_var, font=('Arial', 11), 
                                width=30, bg='white')
        full_name_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Дата рождения
        tk.Label(main_frame, text="Дата рождения*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        
        # Фрейм для даты с подсказкой
        date_frame = tk.Frame(main_frame, bg='#ecf0f1')
        date_frame.grid(row=row, column=1, sticky='ew', pady=8)
        
        birth_date_entry = tk.Entry(date_frame, textvariable=birth_date_var, font=('Arial', 11), 
                                width=15, bg='white')
        birth_date_entry.pack(side=tk.LEFT, ipady=5)
        
        # Подсказка для даты
        tk.Label(date_frame, text="(ГГГГ-ММ-ДД)", font=('Arial', 9), 
                bg='#ecf0f1', fg='#7f8c8d').pack(side=tk.LEFT, padx=5)
        row += 1
        
        # Вид спорта (выпадающий список)
        tk.Label(main_frame, text="Вид спорта*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        sport_type_combo = ttk.Combobox(main_frame, textvariable=sport_type_var, 
                                    values=sport_types, font=('Arial', 11), state="readonly")
        sport_type_combo.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        if sport_type_var.get():
            sport_type_combo.set(sport_type_var.get())
        row += 1
        
        # Разряд (выпадающий список)
        tk.Label(main_frame, text="Разряд*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        rank_combo = ttk.Combobox(main_frame, textvariable=rank_var, 
                                values=ranks, font=('Arial', 11), state="readonly")
        rank_combo.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        if rank_var.get():
            rank_combo.set(rank_var.get())
        row += 1
        
        # Тренер
        tk.Label(main_frame, text="Тренер*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        coach_entry = tk.Entry(main_frame, textvariable=coach_var, font=('Arial', 11), 
                            width=30, bg='white')
        coach_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Телефон
        tk.Label(main_frame, text="Телефон*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        phone_entry = tk.Entry(main_frame, textvariable=phone_var, font=('Arial', 11), 
                            width=30, bg='white')
        phone_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Достижения
        tk.Label(main_frame, text="Достижения", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='nw', pady=8)
        achievements_text = tk.Text(main_frame, height=6, width=40, font=('Arial', 11), 
                                wrap=tk.WORD, bg='white')
        achievements_text.grid(row=row, column=1, sticky='ew', pady=8)
        if achievements_var.get():
            achievements_text.insert('1.0', achievements_var.get())
        row += 1
        
        # Кнопки
        button_frame = tk.Frame(main_frame, bg='#ecf0f1')
        button_frame.grid(row=row, column=0, columnspan=2, pady=30)
        
        def save_athlete():
            """Сохранение данных спортсмена"""
            try:
                # Получение данных из полей
                full_name = full_name_var.get().strip()
                birth_date = birth_date_var.get().strip()
                sport_type = sport_type_var.get().strip()
                rank = rank_var.get().strip()
                coach = coach_var.get().strip()
                phone = phone_var.get().strip()
                achievements = achievements_text.get('1.0', 'end-1c').strip()
                
                # Валидация обязательных полей
                if not all([full_name, birth_date, sport_type, rank, coach, phone]):
                    messagebox.showerror("Ошибка", "Пожалуйста, заполните все обязательные поля (*)")
                    return
                
                # Проверка формата даты
                try:
                    datetime.strptime(birth_date, '%Y-%m-%d')
                except ValueError:
                    messagebox.showerror("Ошибка", "Неверный формат даты. Используйте ГГГГ-ММ-ДД")
                    return
                
                if athlete_id:
                    # Обновление существующего спортсмена
                    self.cursor.execute("""
                        UPDATE Спортсмены 
                        SET ФИО=?, ДатаРождения=?, ВидСпорта=?, Разряд=?, Тренер=?, Телефон=?, Достижения=?
                        WHERE id=?
                    """, (full_name, birth_date, sport_type, rank, coach, phone, achievements, athlete_id))
                    messagebox.showinfo("Успех", "Данные спортсмена обновлены!")
                else:
                    # Добавление нового спортсмена
                    self.cursor.execute("""
                        INSERT INTO Спортсмены (ФИО, ДатаРождения, ВидСпорта, Разряд, Тренер, Телефон, Достижения)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (full_name, birth_date, sport_type, rank, coach, phone, achievements))
                    messagebox.showinfo("Успех", "Спортсмен добавлен!")
                
                self.conn.commit()
                form_window.destroy()
                self.show_athletes()  # Обновляем список
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Произошла ошибка: {str(e)}")
        
        def delete_athlete():
            """Удаление спортсмена"""
            if athlete_id and messagebox.askyesno("Подтверждение", 
                "Вы уверены, что хотите удалить этого спортсмена?\nЭто действие нельзя отменить."):
                
                try:
                    # Проверяем, есть ли связанные результаты
                    self.cursor.execute("SELECT COUNT(*) FROM Результаты WHERE ID_Спортсмена = ?", (athlete_id,))
                    result_count = self.cursor.fetchone()[0]
                    
                    if result_count > 0:
                        if messagebox.askyesno("Предупреждение", 
                            f"У спортсмена есть {result_count} результатов. Удалить все связанные данные?"):
                            # Удаляем связанные результаты
                            self.cursor.execute("DELETE FROM Результаты WHERE ID_Спортсмена = ?", (athlete_id,))
                    
                    # Удаляем спортсмена
                    self.cursor.execute("DELETE FROM Спортсмены WHERE id = ?", (athlete_id,))
                    self.conn.commit()
                    
                    messagebox.showinfo("Успех", "Спортсмен удален!")
                    form_window.destroy()
                    self.show_athletes()  # Обновляем список
                    
                except Exception as e:
                    messagebox.showerror("Ошибка", f"Произошла ошибка при удалении: {str(e)}")
        
        # Кнопка сохранения
        save_btn = tk.Button(button_frame, text="Сохранить", 
                        bg='#176876', fg='white', font=('Arial', 12, 'bold'),
                        command=save_athlete, padx=20, pady=10)
        save_btn.pack(side=tk.LEFT, padx=10)

        
        # Кнопка отмены
        cancel_btn = tk.Button(button_frame, text="❌ Отмена", 
                            bg='#8BB4C7', fg='white', font=('Arial', 12, 'bold'),
                            command=form_window.destroy, padx=20, pady=10)
        cancel_btn.pack(side=tk.LEFT, padx=10)
        
        # Настройка веса колонок для растягивания
        main_frame.columnconfigure(1, weight=1)
        
        # Фокус на первое поле
        full_name_entry.focus_set()
        
        # Обработка нажатия Enter для сохранения
        def on_enter(event):
            save_athlete()
        
        form_window.bind('<Return>', on_enter)

    def delete_athlete(self, athlete_id):
        """Удаление спортсмена через диалоговое окно"""
        if messagebox.askyesno("Подтверждение удаления", 
            "Вы уверены, что хотите удалить этого спортсмена?\nЭто действие нельзя отменить."):
            
            try:
                # Проверяем, есть ли связанные результаты
                self.cursor.execute("SELECT COUNT(*) FROM Результаты WHERE ID_Спортсмена = ?", (athlete_id,))
                result_count = self.cursor.fetchone()[0]
                
                if result_count > 0:
                    if not messagebox.askyesno("Предупреждение", 
                        f"У спортсмена есть {result_count} результатов. Удалить все связанные данные?"):
                        return
                    # Удаляем связанные результаты
                    self.cursor.execute("DELETE FROM Результаты WHERE ID_Спортсмена = ?", (athlete_id,))
                
                # Получаем имя спортсмена для сообщения
                self.cursor.execute("SELECT ФИО FROM Спортсмены WHERE id = ?", (athlete_id,))
                athlete_name = self.cursor.fetchone()[0]
                
                # Удаляем спортсмена
                self.cursor.execute("DELETE FROM Спортсмены WHERE id = ?", (athlete_id,))
                self.conn.commit()
                
                messagebox.showinfo("Успех", f"Спортсмен {athlete_name} удален!")
                self.show_athletes()  # Обновляем список
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Произошла ошибка при удалении: {str(e)}")

    def show_competitions(self):
        self.clear_content_area()
        
        # Заголовок с спортивным оформлением
        header_frame = tk.Frame(self.content_area, bg='#ecf0f1')
        header_frame.pack(fill=tk.X, padx=20, pady=20)
        
        # Спортивный фон для заголовка
        title_bg = tk.Frame(header_frame, bg='#4D7952', height=60)
        title_bg.pack(fill=tk.X)
        title_bg.pack_propagate(False)
        
        tk.Label(title_bg, text="СОРЕВНОВАНИЯ", 
                font=('Arial', 28, 'bold'), bg='#4D7952', fg='white').pack(anchor='center', pady=15)
        
        # Фрейм для кнопок админа
        if self.is_admin:
            btn_frame = tk.Frame(header_frame, bg='#ecf0f1')
            btn_frame.pack(side=tk.RIGHT, pady=10)
            
            add_btn = tk.Button(btn_frame, text="➕ Добавить соревнование", 
                            bg='#176876', fg='white', font=('Arial', 12, 'bold'),
                            command=self.add_competition, padx=15, pady=8)
            add_btn.pack(side=tk.LEFT, padx=5)
            
            refresh_btn = tk.Button(btn_frame, text="Обновить", 
                                bg='#8BB4C7', fg='white', font=('Arial', 12, 'bold'),
                                command=self.show_competitions, padx=15, pady=8)
            refresh_btn.pack(side=tk.LEFT, padx=5)
        
        # Создаем прокручиваемую область для карточек соревнований
        scroll_container = tk.Frame(self.content_area, bg='#ecf0f1')
        scroll_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Создаем canvas и скроллбар
        canvas = tk.Canvas(scroll_container, bg='#ecf0f1', highlightthickness=0)
        scrollbar = ttk.Scrollbar(scroll_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#ecf0f1')
        
        # Настраиваем прокрутку
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        # Указываем ширину окна для растягивания на всю ширину
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=canvas.winfo_width())
        
        # Обновляем ширину при изменении размера окна
        def configure_canvas(event):
            canvas.itemconfig(canvas_window, width=event.width)
        
        canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.bind('<Configure>', configure_canvas)
        
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Упаковываем элементы
        canvas.pack(side="left", fill="both", expand=True, padx=(0, 10))
        scrollbar.pack(side="right", fill="y")
        
        # Настраиваем прокрутку колесиком мыши
        self.setup_mousewheel_scroll(canvas)
        
        # Карточки соревнований с спортивным дизайном
        self.cursor.execute("SELECT id, Название, Дата, Местоположение, ВидСпорта, Статус, ПризовойФонд, КоличествоУчастников FROM Соревнования")
        competitions = self.cursor.fetchall()
        
        # Цвета для разных статусов
        status_colors = {
            'Запланировано': '#176876',
            'Идет': '#8BB4C7', 
            'Завершено': '#8BB4C7',
            'Отменено': '#176876'
        }
        
        for comp in competitions:
            status_color = status_colors.get(comp[5], status_colors['Запланировано'])
            
            # Карточка на всю ширину
            card = tk.Frame(scrollable_frame, bg='white', relief='raised', bd=2)
            card.pack(fill=tk.X, pady=8, padx=0, ipadx=20, ipady=15)
            
            # Верхняя полоса с цветом статуса
            status_bar = tk.Frame(card, bg=status_color, height=5)
            status_bar.pack(fill=tk.X, pady=(0, 10))
            
            # Заголовок и ID
            title_frame = tk.Frame(card, bg='white')
            title_frame.pack(fill=tk.X, padx=20)
            
            tk.Label(title_frame, text=comp[1], font=('Arial', 18, 'bold'), 
                    bg='white', fg='#2c3e50').pack(side=tk.LEFT)
            
            # Бейдж со статусом
            status_badge = tk.Label(title_frame, text=comp[5], font=('Arial', 10, 'bold'),
                                bg=status_color, fg='white', padx=10, pady=2)
            status_badge.pack(side=tk.RIGHT, padx=5)
            
            tk.Label(title_frame, text=f"ID: {comp[0]}", font=('Arial', 12), 
                    bg='white', fg="#ffffff").pack(side=tk.RIGHT, padx=10)
            
            # Основная информация
            info_frame = tk.Frame(card, bg='white')
            info_frame.pack(fill=tk.X, pady=10, padx=20)
            
            # Левая колонка
            left_info = tk.Frame(info_frame, bg='white')
            left_info.pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            info_left = [
                ("📅 Дата", comp[2]),
                ("📍 Местоположение", comp[3]),
                ("🎯 Вид спорта", comp[4])
            ]
            
            for icon, text in info_left:
                row = tk.Frame(left_info, bg='white')
                row.pack(fill=tk.X, pady=2)
                tk.Label(row, text=icon, font=('Arial', 12), bg='white').pack(side=tk.LEFT)
                tk.Label(row, text=text, font=('Arial', 12, 'bold'), bg='white', fg='#7f8c8d').pack(side=tk.LEFT, padx=(5, 0))
            
            # Правая колонка
            right_info = tk.Frame(info_frame, bg='white')
            right_info.pack(side=tk.RIGHT, fill=tk.X, expand=True)
            
            info_right = [
                ("💰 Призовой фонд", f"{comp[6]:,} руб."),
                ("👥 Участники", f"{comp[7]} чел.")
            ]
            
            for icon, text in info_right:
                row = tk.Frame(right_info, bg='white')
                row.pack(fill=tk.X, pady=2)
                tk.Label(row, text=icon, font=('Arial', 12), bg='white').pack(side=tk.LEFT)
                tk.Label(row, text=text, font=('Arial', 12, 'bold'), bg='white', fg='#7f8c8d').pack(side=tk.LEFT, padx=(5, 0))
            
            # Кнопки действий
           # В методе show_competitions замените кнопки действий на:
            if self.is_admin:
                action_frame = tk.Frame(card, bg='white')
                action_frame.pack(fill=tk.X, pady=(0, 5), padx=20)
                
                edit_btn = tk.Button(action_frame, text="Редактировать", 
                                    bg='#8BB4C7', fg='white', font=('Arial', 12, 'bold'),
                                    command=lambda id=comp[0]: self.edit_competition(id),
                                    padx=15, pady=5)
                edit_btn.pack(side=tk.RIGHT, padx=5)
                
                delete_btn = tk.Button(action_frame, text="Удалить", 
                                    bg='#176876', fg='white', font=('Arial', 12, 'bold'),
                                    command=lambda id=comp[0]: self.delete_competition(id),
                                    padx=15, pady=5)
                delete_btn.pack(side=tk.RIGHT, padx=5)
        
        # Если соревнований нет, показываем сообщение
        if not competitions:
            empty_frame = tk.Frame(scrollable_frame, bg='#ecf0f1', height=200)
            empty_frame.pack(fill=tk.BOTH, expand=True)
            empty_frame.pack_propagate(False)
            
            tk.Label(empty_frame, text="🏆 Нет соревнований", 
                    font=('Arial', 24, 'bold'), bg='#ecf0f1', fg='#bdc3c7').pack(expand=True)
            tk.Label(empty_frame, text="Нажмите 'Добавить соревнование' чтобы создать первое соревнование", 
                    font=('Arial', 14), bg='#ecf0f1', fg='#95a5a6').pack()

    def add_competition(self):
        """Добавление нового соревнования"""
        self.competition_form_window("Добавить соревнование", None)

    def edit_competition(self, competition_id):
        """Редактирование существующего соревнования"""
        self.competition_form_window("Редактировать соревнование", competition_id)

    def competition_form_window(self, title, competition_id=None):
        """Окно формы для добавления/редактирования соревнования"""
        form_window = tk.Toplevel(self.root)
        form_window.title(title)
        form_window.geometry("550x650")
        form_window.configure(bg='#ecf0f1')
        form_window.transient(self.root)
        form_window.grab_set()
        
        # Центрирование окна
        form_window.update_idletasks()
        x = (self.root.winfo_screenwidth() - form_window.winfo_width()) // 2
        y = (self.root.winfo_screenheight() - form_window.winfo_height()) // 2
        form_window.geometry(f"+{x}+{y}")
        
        # Заголовок
        tk.Label(form_window, text=title, font=('Arial', 18, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').pack(pady=20)
        
        # Прокручиваемый фрейм для формы
        canvas = tk.Canvas(form_window, bg='#ecf0f1', highlightthickness=0)
        scrollbar = ttk.Scrollbar(form_window, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#ecf0f1')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=20)
        scrollbar.pack(side="right", fill="y")
        
        # Основной фрейм внутри прокручиваемой области
        main_frame = tk.Frame(scrollable_frame, bg='#ecf0f1')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10)
        
        # Переменные для формы
        name_var = tk.StringVar()
        date_var = tk.StringVar()
        location_var = tk.StringVar()
        sport_type_var = tk.StringVar()
        status_var = tk.StringVar()
        prize_fund_var = tk.StringVar()
        participants_var = tk.StringVar()
        
        # Если редактирование, загружаем данные
        if competition_id:
            self.cursor.execute("SELECT * FROM Соревнования WHERE id = ?", (competition_id,))
            competition = self.cursor.fetchone()
            if competition:
                name_var.set(competition[1])
                date_var.set(competition[2])
                location_var.set(competition[3])
                sport_type_var.set(competition[4])
                status_var.set(competition[5])
                prize_fund_var.set(str(competition[6]))
                participants_var.set(str(competition[7]))
        
        # Списки для выпадающих списков
        sport_types = ["Плавание", "Легкая атлетика", "Футбол", "Гимнастика", "Бокс", "Баскетбол", "Волейбол", "Теннис"]
        statuses = ["Запланировано", "Идет", "Завершено", "Отменено"]
        
        # Поля формы
        row = 0
        
        # Название
        tk.Label(main_frame, text="Название*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        name_entry = tk.Entry(main_frame, textvariable=name_var, font=('Arial', 11), 
                            width=30, bg='white')
        name_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Дата
        tk.Label(main_frame, text="Дата*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        
        date_frame = tk.Frame(main_frame, bg='#ecf0f1')
        date_frame.grid(row=row, column=1, sticky='ew', pady=8)
        
        date_entry = tk.Entry(date_frame, textvariable=date_var, font=('Arial', 11), 
                            width=15, bg='white')
        date_entry.pack(side=tk.LEFT, ipady=5)
        
        tk.Label(date_frame, text="(ГГГГ-ММ-ДД)", font=('Arial', 9), 
                bg='#ecf0f1', fg='#7f8c8d').pack(side=tk.LEFT, padx=5)
        row += 1
        
        # Местоположение
        tk.Label(main_frame, text="Местоположение*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        location_entry = tk.Entry(main_frame, textvariable=location_var, font=('Arial', 11), 
                                width=30, bg='white')
        location_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Вид спорта
        tk.Label(main_frame, text="Вид спорта*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        sport_type_combo = ttk.Combobox(main_frame, textvariable=sport_type_var, 
                                    values=sport_types, font=('Arial', 11), state="readonly")
        sport_type_combo.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        if sport_type_var.get():
            sport_type_combo.set(sport_type_var.get())
        row += 1
        
        # Статус
        tk.Label(main_frame, text="Статус*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        status_combo = ttk.Combobox(main_frame, textvariable=status_var, 
                                values=statuses, font=('Arial', 11), state="readonly")
        status_combo.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        if status_var.get():
            status_combo.set(status_var.get())
        row += 1
        
        # Призовой фонд
        tk.Label(main_frame, text="Призовой фонд*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        prize_fund_entry = tk.Entry(main_frame, textvariable=prize_fund_var, font=('Arial', 11), 
                                width=30, bg='white')
        prize_fund_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Количество участников
        tk.Label(main_frame, text="Количество участников*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        participants_entry = tk.Entry(main_frame, textvariable=participants_var, font=('Arial', 11), 
                                    width=30, bg='white')
        participants_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Кнопки
        button_frame = tk.Frame(main_frame, bg='#ecf0f1')
        button_frame.grid(row=row, column=0, columnspan=2, pady=30)
        
        def save_competition():
            """Сохранение данных соревнования"""
            try:
                # Получение данных из полей
                name = name_var.get().strip()
                date = date_var.get().strip()
                location = location_var.get().strip()
                sport_type = sport_type_var.get().strip()
                status = status_var.get().strip()
                prize_fund = prize_fund_var.get().strip()
                participants = participants_var.get().strip()
                
                # Валидация обязательных полей
                if not all([name, date, location, sport_type, status, prize_fund, participants]):
                    messagebox.showerror("Ошибка", "Пожалуйста, заполните все обязательные поля (*)")
                    return
                
                # Проверка формата даты
                try:
                    datetime.strptime(date, '%Y-%m-%d')
                except ValueError:
                    messagebox.showerror("Ошибка", "Неверный формат даты. Используйте ГГГГ-ММ-ДД")
                    return
                
                # Проверка числовых полей
                try:
                    prize_fund_int = int(prize_fund)
                    participants_int = int(participants)
                except ValueError:
                    messagebox.showerror("Ошибка", "Призовой фонд и количество участников должны быть числами")
                    return
                
                if competition_id:
                    # Обновление существующего соревнования
                    self.cursor.execute("""
                        UPDATE Соревнования 
                        SET Название=?, Дата=?, Местоположение=?, ВидСпорта=?, Статус=?, ПризовойФонд=?, КоличествоУчастников=?
                        WHERE id=?
                    """, (name, date, location, sport_type, status, prize_fund_int, participants_int, competition_id))
                    messagebox.showinfo("Успех", "Данные соревнования обновлены!")
                else:
                    # Добавление нового соревнования
                    self.cursor.execute("""
                        INSERT INTO Соревнования (Название, Дата, Местоположение, ВидСпорта, Статус, ПризовойФонд, КоличествоУчастников)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (name, date, location, sport_type, status, prize_fund_int, participants_int))
                    messagebox.showinfo("Успех", "Соревнование добавлено!")
                
                self.conn.commit()
                form_window.destroy()
                self.show_competitions()  # Обновляем список
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Произошла ошибка: {str(e)}")
        
        def delete_competition():
            """Удаление соревнования"""
            if competition_id and messagebox.askyesno("Подтверждение", 
                "Вы уверены, что хотите удалить это соревнование?\nЭто действие нельзя отменить."):
                
                try:
                    # Проверяем, есть ли связанные результаты
                    self.cursor.execute("SELECT COUNT(*) FROM Результаты WHERE ID_Соревнования = ?", (competition_id,))
                    result_count = self.cursor.fetchone()[0]
                    
                    if result_count > 0:
                        if messagebox.askyesno("Предупреждение", 
                            f"У соревнования есть {result_count} результатов. Удалить все связанные данные?"):
                            # Удаляем связанные результаты
                            self.cursor.execute("DELETE FROM Результаты WHERE ID_Соревнования = ?", (competition_id,))
                    
                    # Удаляем соревнование
                    self.cursor.execute("DELETE FROM Соревнования WHERE id = ?", (competition_id,))
                    self.conn.commit()
                    
                    messagebox.showinfo("Успех", "Соревнование удалено!")
                    form_window.destroy()
                    self.show_competitions()  # Обновляем список
                    
                except Exception as e:
                    messagebox.showerror("Ошибка", f"Произошла ошибка при удаления: {str(e)}")
        
        # Кнопка сохранения
        save_btn = tk.Button(button_frame, text="Сохранить", 
                        bg='#176876', fg='white', font=('Arial', 12, 'bold'),
                        command=save_competition, padx=20, pady=10)
        save_btn.pack(side=tk.LEFT, padx=10)
        
        # Кнопка отмены
        cancel_btn = tk.Button(button_frame, text="Отмена", 
                            bg='#8BB4C7', fg='white', font=('Arial', 12, 'bold'),
                            command=form_window.destroy, padx=20, pady=10)
        cancel_btn.pack(side=tk.LEFT, padx=10)
        
        # Настройка веса колонок для растягивания
        main_frame.columnconfigure(1, weight=1)
        
        # Фокус на первое поле
        name_entry.focus_set()
        
        # Обработка нажатия Enter для сохранения
        def on_enter(event):
            save_competition()
        
        form_window.bind('<Return>', on_enter)

    def delete_competition(self, competition_id):
        """Удаление соревнования через диалоговое окно"""
        if messagebox.askyesno("Подтверждение удаления", 
            "Вы уверены, что хотите удалить это соревнование?\nЭто действие нельзя отменить."):
            
            try:
                # Проверяем, есть ли связанные результаты
                self.cursor.execute("SELECT COUNT(*) FROM Результаты WHERE ID_Соревнования = ?", (competition_id,))
                result_count = self.cursor.fetchone()[0]
                
                if result_count > 0:
                    if not messagebox.askyesno("Предупреждение", 
                        f"У соревнования есть {result_count} результатов. Удалить все связанные данные?"):
                        return
                    # Удаляем связанные результаты
                    self.cursor.execute("DELETE FROM Результаты WHERE ID_Соревнования = ?", (competition_id,))
                
                # Получаем название соревнования для сообщения
                self.cursor.execute("SELECT Название FROM Соревнования WHERE id = ?", (competition_id,))
                competition_name = self.cursor.fetchone()[0]
                
                # Удаляем соревнование
                self.cursor.execute("DELETE FROM Соревнования WHERE id = ?", (competition_id,))
                self.conn.commit()
                
                messagebox.showinfo("Успех", f"Соревнование '{competition_name}' удалено!")
                self.show_competitions()  # Обновляем список
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Произошла ошибка при удалении: {str(e)}")
    
    def show_standards(self):
        self.clear_content_area()
        
        # Заголовок с спортивным оформлением
        header_frame = tk.Frame(self.content_area, bg='#ecf0f1')
        header_frame.pack(fill=tk.X, padx=20, pady=20)
        
        # Спортивный фон для заголовка
        title_bg = tk.Frame(header_frame, bg='#4D7952', height=60)
        title_bg.pack(fill=tk.X)
        title_bg.pack_propagate(False)
        
        tk.Label(title_bg, text="НОРМАТИВЫ", 
                font=('Arial', 28, 'bold'), bg='#4D7952', fg='white').pack(anchor='center', pady=15)
        
        # Фрейм для кнопок админа (ПОД заголовком)
        admin_buttons_frame = tk.Frame(header_frame, bg='#ecf0f1')
        admin_buttons_frame.pack(fill=tk.X, pady=(20, 0))

        # Кнопки для админа
        if self.is_admin:
            btn_frame = tk.Frame(header_frame, bg='#ecf0f1')
            btn_frame.pack(side=tk.RIGHT)
            
            add_btn = tk.Button(btn_frame, text="➕ Добавить норматив", 
                            bg='#176876', fg='white', font=('Arial', 12, 'bold'),
                            command=self.add_standard, padx=15, pady=8)
            add_btn.pack(side=tk.LEFT, padx=5)
            
            refresh_btn = tk.Button(btn_frame, text=" Обновить", 
                                bg='#8BB4C7', fg='white', font=('Arial', 12, 'bold'),
                                command=self.show_standards, padx=15, pady=8)
            refresh_btn.pack(side=tk.LEFT, padx=5)
        
        # Создаем прокручиваемую область для карточек нормативов
        scroll_container = tk.Frame(self.content_area, bg='#ecf0f1')
        scroll_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Создаем canvas и скроллбар
        canvas = tk.Canvas(scroll_container, bg='#ecf0f1', highlightthickness=0)
        scrollbar = ttk.Scrollbar(scroll_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#ecf0f1')
        
        # Настраиваем прокрутку
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        # Указываем ширину окна для растягивания на всю ширину
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=canvas.winfo_width())
        
        # Обновляем ширину при изменении размера окна
        def configure_canvas(event):
            canvas.itemconfig(canvas_window, width=event.width)
        
        canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.bind('<Configure>', configure_canvas)
        
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Упаковываем элементы
        canvas.pack(side="left", fill="both", expand=True, padx=(0, 10))
        scrollbar.pack(side="right", fill="y")
        
        # Настраиваем прокрутку колесиком мыши
        self.setup_mousewheel_scroll(canvas)
        
        # Карточки нормативов с спортивным дизайном
        self.cursor.execute("SELECT id, ВидСпорта, Разряд, Упражнение, МинЗначение, МаксЗначение, ЕдиницаИзмерения, Описание FROM Нормативы")
        standards = self.cursor.fetchall()
        
        # Цвета для разных видов спорта
        sport_colors = {
            'Плавание': '#176876',
            'Легкая атлетика': '#8BB4C7',
            'Футбол': '#176876',
            'Гимнастика': '#8BB4C7',
            'Бокс': '#176876',
            'Баскетбол': '#8BB4C7',
            'Волейбол': '#176876',
            'Теннис': '#8BB4C7',
            'default': '#176876'
        }
        
        for standard in standards:
            sport_color = sport_colors.get(standard[1], sport_colors['default'])
            
            # Карточка на всю ширину
            card = tk.Frame(scrollable_frame, bg='white', relief='raised', bd=2)
            card.pack(fill=tk.X, pady=8, padx=0, ipadx=20, ipady=15)
            
            # Верхняя полоса с цветом вида спорта
            sport_bar = tk.Frame(card, bg=sport_color, height=5)
            sport_bar.pack(fill=tk.X, pady=(0, 10))
            
            # Заголовок и ID
            title_frame = tk.Frame(card, bg='white')
            title_frame.pack(fill=tk.X, padx=20)
            
            tk.Label(title_frame, text=standard[3], font=('Arial', 18, 'bold'), 
                    bg='white', fg='#2c3e50').pack(side=tk.LEFT)
            
            # Бейдж с видом спорта
            sport_badge = tk.Label(title_frame, text=standard[1], font=('Arial', 10, 'bold'),
                                bg=sport_color, fg='white', padx=10, pady=2)
            sport_badge.pack(side=tk.RIGHT, padx=5)
            
            tk.Label(title_frame, text=f"ID: {standard[0]}", font=('Arial', 12), 
                    bg='white', fg="#ffffff").pack(side=tk.RIGHT, padx=10)
            
            # Основная информация
            info_frame = tk.Frame(card, bg='white')
            info_frame.pack(fill=tk.X, pady=10, padx=20)
            
            # Левая колонка
            left_info = tk.Frame(info_frame, bg='white')
            left_info.pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            info_left = [
                ("🎯 Вид спорта", standard[1]),
                ("🏅 Разряд", standard[2]),
                ("📏 Диапазон", f"{standard[4]} - {standard[5]} {standard[6]}")
            ]
            
            for icon, text in info_left:
                row = tk.Frame(left_info, bg='white')
                row.pack(fill=tk.X, pady=2)
                tk.Label(row, text=icon, font=('Arial', 12), bg='white').pack(side=tk.LEFT)
                tk.Label(row, text=text, font=('Arial', 12, 'bold'), bg='white', fg='#7f8c8d').pack(side=tk.LEFT, padx=(5, 0))
            
            # Правая колонка
            right_info = tk.Frame(info_frame, bg='white')
            right_info.pack(side=tk.RIGHT, fill=tk.X, expand=True)
            
            info_right = [
                ("📝 Упражнение", standard[3]),
                ("📊 Единица измерения", standard[6])
            ]
            
            for icon, text in info_right:
                row = tk.Frame(right_info, bg='white')
                row.pack(fill=tk.X, pady=2)
                tk.Label(row, text=icon, font=('Arial', 12), bg='white').pack(side=tk.LEFT)
                tk.Label(row, text=text, font=('Arial', 12, 'bold'), bg='white', fg='#7f8c8d').pack(side=tk.LEFT, padx=(5, 0))
            
            # Разделительная линия
            separator = tk.Frame(card, bg='#ecf0f1', height=1)
            separator.pack(fill=tk.X, pady=10, padx=20)
            
            # Описание - полная ширина без ограничений
            if standard[7]:
                description_frame = tk.Frame(card, bg='#E0E1E3', relief='solid', bd=1)
                description_frame.pack(fill=tk.X, pady=(0, 10), padx=20, ipadx=10, ipady=5)
                
                tk.Label(description_frame, text="Описание:", 
                        font=('Arial', 12, 'bold'), bg='#E0E1E3', fg="#000000").pack(anchor='w', padx=10, pady=5)
                
                description_text = standard[7]
                description_label = tk.Label(description_frame, text=description_text, 
                        font=('Arial', 12, 'bold'), bg='#E0E1E3', fg="#000000", 
                        justify='left', anchor='w',
                        wraplength=1400)
                description_label.pack(anchor='w', padx=10, pady=(0, 5))
            
            # Кнопки действий
            if self.is_admin:
                action_frame = tk.Frame(card, bg='white')
                action_frame.pack(fill=tk.X, pady=(0, 5), padx=20)
                
                edit_btn = tk.Button(action_frame, text="Редактировать", 
                                    bg='#8BB4C7', fg='white', font=('Arial', 12, 'bold'),
                                    command=lambda id=standard[0]: self.edit_standard(id),
                                    padx=15, pady=5)
                edit_btn.pack(side=tk.RIGHT, padx=5)
                
                delete_btn = tk.Button(action_frame, text="Удалить", 
                                    bg='#176876', fg='white', font=('Arial', 12, 'bold'),
                                    command=lambda id=standard[0]: self.delete_standard(id),
                                    padx=15, pady=5)
                delete_btn.pack(side=tk.RIGHT, padx=5)
        
        # Если нормативов нет, показываем сообщение
        if not standards:
            empty_frame = tk.Frame(scrollable_frame, bg='#ecf0f1', height=200)
            empty_frame.pack(fill=tk.BOTH, expand=True)
            empty_frame.pack_propagate(False)
            
            tk.Label(empty_frame, text="📊 Нет нормативов", 
                    font=('Arial', 24, 'bold'), bg='#ecf0f1', fg='#bdc3c7').pack(expand=True)
            tk.Label(empty_frame, text="Нажмите 'Добавить норматив' чтобы создать первый норматив", 
                    font=('Arial', 14), bg='#ecf0f1', fg='#95a5a6').pack()
    
    def show_results(self):
        self.clear_content_area()
        
        # Заголовок с спортивным оформлением
        header_frame = tk.Frame(self.content_area, bg='#ecf0f1')
        header_frame.pack(fill=tk.X, padx=20, pady=20)
        
        # Спортивный фон для заголовка
        title_bg = tk.Frame(header_frame, bg='#4D7952', height=60)
        title_bg.pack(fill=tk.X)
        title_bg.pack_propagate(False)
        
        tk.Label(title_bg, text="РЕЗУЛЬТАТЫ", 
                font=('Arial', 28, 'bold'), bg='#4D7952', fg='white').pack(anchor='center', pady=15)
        
        admin_buttons_frame = tk.Frame(header_frame, bg='#ecf0f1')
        admin_buttons_frame.pack(fill=tk.X, pady=(20, 0)) 

        # Фрейм для кнопок админа
        if self.is_admin:
            btn_frame = tk.Frame(header_frame, bg='#ecf0f1')
            btn_frame.pack(side=tk.RIGHT)
            
            add_btn = tk.Button(btn_frame, text="➕ Добавить результат", 
                            bg='#176876', fg='white', font=('Arial', 12, 'bold'),
                            command=self.add_result, padx=15, pady=8)
            add_btn.pack(side=tk.LEFT, padx=5)
            
            refresh_btn = tk.Button(btn_frame, text=" Обновить", 
                                bg='#8BB4C7', fg='white', font=('Arial', 12, 'bold'),
                                command=self.show_results, padx=15, pady=8)
            refresh_btn.pack(side=tk.LEFT, padx=5)
        
        # Создаем прокручиваемую область для карточек результатов
        scroll_container = tk.Frame(self.content_area, bg='#ecf0f1')
        scroll_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Создаем canvas и скроллбар
        canvas = tk.Canvas(scroll_container, bg='#ecf0f1', highlightthickness=0)
        scrollbar = ttk.Scrollbar(scroll_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#ecf0f1')
        
        # Настраиваем прокрутку
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        # Указываем ширину окна для растягивания на всю ширину
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=canvas.winfo_width())
        
        # Обновляем ширину при изменении размера окна
        def configure_canvas(event):
            canvas.itemconfig(canvas_window, width=event.width)
        
        canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.bind('<Configure>', configure_canvas)
        
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Упаковываем элементы
        canvas.pack(side="left", fill="both", expand=True, padx=(0, 10))
        scrollbar.pack(side="right", fill="y")
        
        # Настраиваем прокрутку колесиком мыши
        self.setup_mousewheel_scroll(canvas)
        
        # SQL запрос для получения результатов с именами спортсменов и названиями соревнований
        self.cursor.execute("""
            SELECT r.id, s.ФИО, c.Название, r.Упражнение, r.Результат, r.ДатаРезультата, r.Место,
                s.ВидСпорта, c.ВидСпорта as СоревнованиеВидСпорта
            FROM Результаты r
            JOIN Спортсмены s ON r.ID_Спортсмена = s.id
            JOIN Соревнования c ON r.ID_Соревнования = c.id
            ORDER BY r.ДатаРезультата DESC
        """)
        results = self.cursor.fetchall()
        
        # Цвета для разных видов спорта
        sport_colors = {
            'Плавание': '#176876',
            'Легкая атлетика': '#8BB4C7',
            'Футбол': '#176876',
            'Гимнастика': '#8BB4C7',
            'Бокс': '#176876',
            'Баскетбол': '#8BB4C7',
            'Волейбол': '#176876',
            'Теннис': '#8BB4C7',
            'default': '#176876'
        }
        
        for result in results:
            sport_color = sport_colors.get(result[7], sport_colors['default'])
            
            # Карточка на всю ширину
            card = tk.Frame(scrollable_frame, bg='white', relief='raised', bd=2)
            card.pack(fill=tk.X, pady=8, padx=0, ipadx=20, ipady=15)
            
            # Верхняя полоса с цветом вида спорта
            sport_bar = tk.Frame(card, bg=sport_color, height=5)
            sport_bar.pack(fill=tk.X, pady=(0, 10))
            
            # Заголовок и ID
            title_frame = tk.Frame(card, bg='white')
            title_frame.pack(fill=tk.X, padx=20)
            
            tk.Label(title_frame, text=f"{result[1]} - {result[2]}", font=('Arial', 18, 'bold'), 
                    bg='white', fg='#2c3e50').pack(side=tk.LEFT)
            
            # Бейдж с видом спорта
            sport_badge = tk.Label(title_frame, text=result[7], font=('Arial', 10, 'bold'),
                                bg=sport_color, fg='white', padx=10, pady=2)
            sport_badge.pack(side=tk.RIGHT, padx=5)
            
            tk.Label(title_frame, text=f"ID: {result[0]}", font=('Arial', 12), 
                    bg='white', fg="#ffffff").pack(side=tk.RIGHT, padx=10)
            
            # Основная информация
            info_frame = tk.Frame(card, bg='white')
            info_frame.pack(fill=tk.X, pady=10, padx=20)
            
            # Левая колонка
            left_info = tk.Frame(info_frame, bg='white')
            left_info.pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            info_left = [
                ("👤 Спортсмен", result[1]),
                ("🏆 Соревнование", result[2]),
                ("💪 Упражнение", result[3])
            ]
            
            for icon, text in info_left:
                row = tk.Frame(left_info, bg='white')
                row.pack(fill=tk.X, pady=2)
                tk.Label(row, text=icon, font=('Arial', 12), bg='white').pack(side=tk.LEFT)
                tk.Label(row, text=text, font=('Arial', 12, 'bold'), bg='white', fg='#7f8c8d').pack(side=tk.LEFT, padx=(5, 0))
            
            # Правая колонка
            right_info = tk.Frame(info_frame, bg='white')
            right_info.pack(side=tk.RIGHT, fill=tk.X, expand=True)
            
            info_right = [
                ("📅 Дата", result[5]),
                ("🏅 Место", f"{result[6]} место"),
                ("🎯 Результат", str(result[4]))
            ]
            
            for icon, text in info_right:
                row = tk.Frame(right_info, bg='white')
                row.pack(fill=tk.X, pady=2)
                tk.Label(row, text=icon, font=('Arial', 12), bg='white').pack(side=tk.LEFT)
                tk.Label(row, text=text, font=('Arial', 12, 'bold'), bg='white', fg='#7f8c8d').pack(side=tk.LEFT, padx=(5, 0))
            
            # Кнопки действий
            if self.is_admin:
                action_frame = tk.Frame(card, bg='white')
                action_frame.pack(fill=tk.X, pady=(0, 5), padx=20)
                
                edit_btn = tk.Button(action_frame, text="Редактировать", 
                                    bg='#8BB4C7', fg='white', font=('Arial', 12, 'bold'),
                                    command=lambda id=result[0]: self.edit_result(id),
                                    padx=15, pady=5)
                edit_btn.pack(side=tk.RIGHT, padx=5)
                
                delete_btn = tk.Button(action_frame, text="Удалить", 
                                    bg='#176876', fg='white', font=('Arial', 12, 'bold'),
                                    command=lambda id=result[0]: self.delete_result(id),
                                    padx=15, pady=5)
                delete_btn.pack(side=tk.RIGHT, padx=5)
        
        # Если результатов нет, показываем сообщение
        if not results:
            empty_frame = tk.Frame(scrollable_frame, bg='#ecf0f1', height=200)
            empty_frame.pack(fill=tk.BOTH, expand=True)
            empty_frame.pack_propagate(False)
            
            tk.Label(empty_frame, text="📊 Нет результатов", 
                    font=('Arial', 24, 'bold'), bg='#ecf0f1', fg='#bdc3c7').pack(expand=True)
            tk.Label(empty_frame, text="Нажмите 'Добавить результат' чтобы создать первую запись", 
                    font=('Arial', 14), bg='#ecf0f1', fg='#95a5a6').pack()
    
    def show_complexes(self):
        self.clear_content_area()
        
        # Заголовок с спортивным оформлением
        header_frame = tk.Frame(self.content_area, bg='#ecf0f1')
        header_frame.pack(fill=tk.X, padx=20, pady=20)
        
        # Спортивный фон для заголовка
        title_bg = tk.Frame(header_frame, bg='#4D7952', height=60)
        title_bg.pack(fill=tk.X)
        title_bg.pack_propagate(False)
        
        tk.Label(title_bg, text="СПОРТИВНЫЕ КОМПЛЕКСЫ", 
                font=('Arial', 28, 'bold'), bg='#4D7952', fg='white').pack(anchor='center', pady=15)
        
        # Фрейм для кнопок админа (ПОД заголовком)
        admin_buttons_frame = tk.Frame(header_frame, bg='#ecf0f1')
        admin_buttons_frame.pack(fill=tk.X, pady=(20, 0))

        # Фрейм для кнопок админа
        if self.is_admin:
            btn_frame = tk.Frame(header_frame, bg='#ecf0f1')
            btn_frame.pack(side=tk.RIGHT)
            
            add_btn = tk.Button(btn_frame, text="➕ Добавить комплекс", 
                            bg='#176876', fg='white', font=('Arial', 12, 'bold'),
                            command=self.add_complex, padx=15, pady=8)
            add_btn.pack(side=tk.LEFT, padx=5)
            
            refresh_btn = tk.Button(btn_frame, text=" Обновить", 
                                bg='#8BB4C7', fg='white', font=('Arial', 12, 'bold'),
                                command=self.show_complexes, padx=15, pady=8)
            refresh_btn.pack(side=tk.LEFT, padx=5)
        
        # Создаем прокручиваемую область для карточек комплексов
        scroll_container = tk.Frame(self.content_area, bg='#ecf0f1')
        scroll_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Создаем canvas и скроллбар
        canvas = tk.Canvas(scroll_container, bg='#ecf0f1', highlightthickness=0)
        scrollbar = ttk.Scrollbar(scroll_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#ecf0f1')
        
        # Настраиваем прокрутку
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        # Указываем ширину окна для растягивания на всю ширину
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=canvas.winfo_width())
        
        # Обновляем ширину при изменении размера окна
        def configure_canvas(event):
            canvas.itemconfig(canvas_window, width=event.width)
        
        canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.bind('<Configure>', configure_canvas)
        
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Упаковываем элементы
        canvas.pack(side="left", fill="both", expand=True, padx=(0, 10))
        scrollbar.pack(side="right", fill="y")
        
        # Настраиваем прокрутку колесиком мыши
        self.setup_mousewheel_scroll(canvas)
        
        # Карточки комплексов с спортивным дизайном
        self.cursor.execute("SELECT id, Название, Адрес, Телефон, Директор, Вместимость, Удобства, Рейтинг FROM СпортивныеКомплексы")
        complexes = self.cursor.fetchall()
        
        # Цвета для разных рейтингов
        def get_rating_color(rating):
            if rating >= 4.5:
                return '#176876'
            elif rating >= 4.0:
                return '#8BB4C7'
            elif rating >= 3.0:
                return '#176876'
            else:
                return '#8BB4C7'
        
        for comp in complexes:
            rating_color = get_rating_color(comp[7])
            
            # Карточка на всю ширину
            card = tk.Frame(scrollable_frame, bg='white', relief='raised', bd=2)
            card.pack(fill=tk.X, pady=8, padx=0, ipadx=20, ipady=15)
            
            # Верхняя полоса с цветом рейтинга
            rating_bar = tk.Frame(card, bg=rating_color, height=5)
            rating_bar.pack(fill=tk.X, pady=(0, 10))
            
            # Заголовок и ID
            title_frame = tk.Frame(card, bg='white')
            title_frame.pack(fill=tk.X, padx=20)
            
            tk.Label(title_frame, text=comp[1], font=('Arial', 18, 'bold'), 
                    bg='white', fg='#2c3e50').pack(side=tk.LEFT)
            
            # Бейдж с рейтингом
            rating_badge = tk.Label(title_frame, text=f"⭐ {comp[7]}", font=('Arial', 10, 'bold'),
                                bg=rating_color, fg='white', padx=10, pady=2)
            rating_badge.pack(side=tk.RIGHT, padx=5)
            
            tk.Label(title_frame, text=f"ID: {comp[0]}", font=('Arial', 12), 
                    bg='white', fg="#ffffff").pack(side=tk.RIGHT, padx=10)
            
            # Основная информация
            info_frame = tk.Frame(card, bg='white')
            info_frame.pack(fill=tk.X, pady=10, padx=20)
            
            # Левая колонка
            left_info = tk.Frame(info_frame, bg='white')
            left_info.pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            info_left = [
                ("📍 Адрес", comp[2]),
                ("📞 Телефон", comp[3]),
                ("👨‍💼 Директор", comp[4])
            ]
            
            for icon, text in info_left:
                row = tk.Frame(left_info, bg='white')
                row.pack(fill=tk.X, pady=2)
                tk.Label(row, text=icon, font=('Arial', 12), bg='white').pack(side=tk.LEFT)
                tk.Label(row, text=text, font=('Arial', 12, 'bold'), bg='white', fg='#7f8c8d').pack(side=tk.LEFT, padx=(5, 0))
            
            # Правая колонка
            right_info = tk.Frame(info_frame, bg='white')
            right_info.pack(side=tk.RIGHT, fill=tk.X, expand=True)
            
            info_right = [
                ("👥 Вместимость", f"{comp[5]} чел."),
                ("⭐ Рейтинг", f"{comp[7]}/5")
            ]
            
            for icon, text in info_right:
                row = tk.Frame(right_info, bg='white')
                row.pack(fill=tk.X, pady=2)
                tk.Label(row, text=icon, font=('Arial', 12), bg='white').pack(side=tk.LEFT)
                tk.Label(row, text=text, font=('Arial', 12, 'bold'), bg='white', fg='#7f8c8d').pack(side=tk.LEFT, padx=(5, 0))
            
            # Разделительная линия
            separator = tk.Frame(card, bg='#ecf0f1', height=1)
            separator.pack(fill=tk.X, pady=10, padx=20)
            
            # Удобства - полная ширина без ограничений
            if comp[6]:
                facilities_frame = tk.Frame(card, bg='#E0E1E3', relief='solid', bd=1)
                facilities_frame.pack(fill=tk.X, pady=(0, 10), padx=20, ipadx=10, ipady=5)
                
                tk.Label(facilities_frame, text="Удобства:", 
                        font=('Arial', 12, 'bold'), bg='#E0E1E3', fg="#000000").pack(anchor='w', padx=10, pady=5)
                
                facilities_text = comp[6]
                facilities_label = tk.Label(facilities_frame, text=facilities_text, 
                        font=('Arial', 12, 'bold'), bg='#E0E1E3', fg="#000000", 
                        justify='left', anchor='w',
                        wraplength=1400)
                facilities_label.pack(anchor='w', padx=10, pady=(0, 5))
            
            # Кнопки действий
            if self.is_admin:
                action_frame = tk.Frame(card, bg='white')
                action_frame.pack(fill=tk.X, pady=(0, 5), padx=20)
                
                edit_btn = tk.Button(action_frame, text="Редактировать", 
                                    bg='#8BB4C7', fg='white', font=('Arial', 12, 'bold'),
                                    command=lambda id=comp[0]: self.edit_complex(id),
                                    padx=15, pady=5)
                edit_btn.pack(side=tk.RIGHT, padx=5)
                
                delete_btn = tk.Button(action_frame, text="Удалить", 
                                    bg='#176876', fg='white', font=('Arial', 12, 'bold'),
                                    command=lambda id=comp[0]: self.delete_complex(id),
                                    padx=15, pady=5)
                delete_btn.pack(side=tk.RIGHT, padx=5)
        
        # Если комплексов нет, показываем сообщение
        if not complexes:
            empty_frame = tk.Frame(scrollable_frame, bg='#ecf0f1', height=200)
            empty_frame.pack(fill=tk.BOTH, expand=True)
            empty_frame.pack_propagate(False)
            
            tk.Label(empty_frame, text="🏢 Нет спортивных комплексов", 
                    font=('Arial', 24, 'bold'), bg='#ecf0f1', fg='#bdc3c7').pack(expand=True)
            tk.Label(empty_frame, text="Нажмите 'Добавить комплекс' чтобы создать первый комплекс", 
                    font=('Arial', 14), bg='#ecf0f1', fg='#95a5a6').pack()
    
    def show_news(self):
        self.clear_content_area()
        
        # Заголовок с спортивным оформлением
        header_frame = tk.Frame(self.content_area, bg='#ecf0f1')
        header_frame.pack(fill=tk.X, padx=20, pady=20)
        
        # Спортивный фон для заголовка
        title_bg = tk.Frame(header_frame, bg='#4D7952', height=60)
        title_bg.pack(fill=tk.X)
        title_bg.pack_propagate(False)
        
        tk.Label(title_bg, text="НОВОСТИ", 
                font=('Arial', 28, 'bold'), bg='#4D7952', fg='white').pack(anchor='center', pady=15)
        
        # Фрейм для кнопок админа (ПОД заголовком)
        admin_buttons_frame = tk.Frame(header_frame, bg='#ecf0f1')
        admin_buttons_frame.pack(fill=tk.X, pady=(20, 0))

        # Кнопки для админа
        if self.is_admin:
            btn_frame = tk.Frame(header_frame, bg='#ecf0f1')
            btn_frame.pack(side=tk.RIGHT)
            
            add_btn = tk.Button(btn_frame, text="➕ Добавить новость", 
                            bg='#176876', fg='white', font=('Arial', 12, 'bold'),
                            command=self.add_news, padx=15, pady=8)
            add_btn.pack(side=tk.LEFT, padx=5)
            
            refresh_btn = tk.Button(btn_frame, text=" Обновить", 
                                bg='#8BB4C7', fg='white', font=('Arial', 12, 'bold'),
                                command=self.show_news, padx=15, pady=8)
            refresh_btn.pack(side=tk.LEFT, padx=5)
        
        # Создаем прокручиваемую область для карточек новостей
        scroll_container = tk.Frame(self.content_area, bg='#ecf0f1')
        scroll_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Создаем canvas и скроллбар
        canvas = tk.Canvas(scroll_container, bg='#ecf0f1', highlightthickness=0)
        scrollbar = ttk.Scrollbar(scroll_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#ecf0f1')
        
        # Настраиваем прокрутку
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        # Указываем ширину окна для растягивания на всю ширину
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=canvas.winfo_width())
        
        # Обновляем ширину при изменении размера окна
        def configure_canvas(event):
            canvas.itemconfig(canvas_window, width=event.width)
        
        canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.bind('<Configure>', configure_canvas)
        
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Упаковываем элементы
        canvas.pack(side="left", fill="both", expand=True, padx=(0, 10))
        scrollbar.pack(side="right", fill="y")
        
        # Настраиваем прокрутку колесиком мыши
        self.setup_mousewheel_scroll(canvas)
        
        # Карточки новостей с спортивным дизайном
        self.cursor.execute("SELECT id, Заголовок, Содержание, ДатаПубликации, Автор, Категория FROM Новости ORDER BY ДатаПубликации DESC")
        news_items = self.cursor.fetchall()
        
        # Цвета для разных категорий
        category_colors = {
            'События': '#176876',
            'Нормативы': '#8BB4C7',
            'Объявления': '#176876',
            'Набор': '#8BB4C7',
            'Достижения': '#176876',
            'Новости': '#8BB4C7',
            'Награды': '#176876',
            'Общие': '#8BB4C7',
            'default': '#176876'
        }
        
        for news in news_items:
            category_color = category_colors.get(news[5], category_colors['default'])
            
            # Карточка на всю ширину
            card = tk.Frame(scrollable_frame, bg='white', relief='raised', bd=2)
            card.pack(fill=tk.X, pady=8, padx=0, ipadx=20, ipady=15)
            
            # Верхняя полоса с цветом категории
            category_bar = tk.Frame(card, bg=category_color, height=5)
            category_bar.pack(fill=tk.X, pady=(0, 10))
            
            # Заголовок и ID
            title_frame = tk.Frame(card, bg='white')
            title_frame.pack(fill=tk.X, padx=20)
            
            tk.Label(title_frame, text=news[1], font=('Arial', 18, 'bold'), 
                    bg='white', fg='#2c3e50').pack(side=tk.LEFT)
            
            tk.Label(title_frame, text=f"ID: {news[0]}", font=('Arial', 12), 
                    bg='white', fg="#ffffff").pack(side=tk.RIGHT, padx=10)
            
            # Информация об авторе, дате и категории - сразу под заголовком
            info_frame = tk.Frame(card, bg='white')
            info_frame.pack(fill=tk.X, pady=10, padx=20)
            
            # Левая колонка - автор и категория
            left_info = tk.Frame(info_frame, bg='white')
            left_info.pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            # Автор
            author_row = tk.Frame(left_info, bg='white')
            author_row.pack(fill=tk.X, pady=2)
            tk.Label(author_row, text="👤 Автор:", font=('Arial', 12), bg='white').pack(side=tk.LEFT)
            tk.Label(author_row, text=news[4], font=('Arial', 12, 'bold'), bg='white', fg='#7f8c8d').pack(side=tk.LEFT, padx=(5, 0))
            
            # Категория
            category_row = tk.Frame(left_info, bg='white')
            category_row.pack(fill=tk.X, pady=2)
            tk.Label(category_row, text="Категория:", font=('Arial', 12), bg='white').pack(side=tk.LEFT)
            # Бейдж категории с цветом
            category_badge = tk.Label(category_row, text=news[5], font=('Arial', 10, 'bold'),
                                bg=category_color, fg='white', padx=8, pady=2)
            category_badge.pack(side=tk.LEFT, padx=(5, 0))
            
            # Правая колонка - дата
            right_info = tk.Frame(info_frame, bg='white')
            right_info.pack(side=tk.RIGHT, fill=tk.X, expand=True)
            
            date_row = tk.Frame(right_info, bg='white')
            date_row.pack(fill=tk.X, pady=2)
            tk.Label(date_row, text="📅 Дата публикации:", font=('Arial', 12), bg='white').pack(side=tk.LEFT)
            tk.Label(date_row, text=news[3], font=('Arial', 12, 'bold'), bg='white', fg='#7f8c8d').pack(side=tk.LEFT, padx=(5, 0))
            
            # Разделительная линия
            separator = tk.Frame(card, bg='#ecf0f1', height=1)
            separator.pack(fill=tk.X, pady=10, padx=20)
            
            # Содержание - внизу под разделительной линией
            if news[2]:
                content_frame = tk.Frame(card, bg='#E0E1E3', relief='solid', bd=1)
                content_frame.pack(fill=tk.X, pady=(0, 10), padx=20, ipadx=10, ipady=5)
                
                tk.Label(content_frame, text="📝 Содержание:", 
                        font=('Arial', 12, 'bold'), bg='#E0E1E3', fg="#000000").pack(anchor='w', padx=10, pady=5)
                
                content_text = news[2]
                content_label = tk.Label(content_frame, text=content_text, 
                        font=('Arial', 12), bg='#E0E1E3', fg="#000000", 
                        justify='left', anchor='w',
                        wraplength=1400)
                content_label.pack(anchor='w', padx=10, pady=(0, 5))
            
            # Кнопки действий
            if self.is_admin:
                action_frame = tk.Frame(card, bg='white')
                action_frame.pack(fill=tk.X, pady=(0, 5), padx=20)
                
                edit_btn = tk.Button(action_frame, text="Редактировать", 
                                    bg='#8BB4C7', fg='white', font=('Arial', 12, 'bold'),
                                    command=lambda id=news[0]: self.edit_news(id),
                                    padx=15, pady=5)
                edit_btn.pack(side=tk.RIGHT, padx=5)
                
                delete_btn = tk.Button(action_frame, text="Удалить", 
                                    bg='#176876', fg='white', font=('Arial', 12, 'bold'),
                                    command=lambda id=news[0]: self.delete_news(id),
                                    padx=15, pady=5)
                delete_btn.pack(side=tk.RIGHT, padx=5)
        
        # Если новостей нет, показываем сообщение
        if not news_items:
            empty_frame = tk.Frame(scrollable_frame, bg='#ecf0f1', height=200)
            empty_frame.pack(fill=tk.BOTH, expand=True)
            empty_frame.pack_propagate(False)
            
            tk.Label(empty_frame, text="📰 Нет новостей", 
                    font=('Arial', 24, 'bold'), bg='#ecf0f1', fg='#bdc3c7').pack(expand=True)
            tk.Label(empty_frame, text="Нажмите 'Добавить новость' чтобы создать первую новость", 
                    font=('Arial', 14), bg='#ecf0f1', fg='#95a5a6').pack()

    def add_news(self):
        """Добавление новой новости"""
        self.news_form_window("Добавить новость", None)

    def edit_news(self, news_id):
        """Редактирование существующей новости"""
        self.news_form_window("Редактировать новость", news_id)

    def news_form_window(self, title, news_id=None):
        """Окно формы для добавления/редактирования новости"""
        form_window = tk.Toplevel(self.root)
        form_window.title(title)
        form_window.geometry("600x650")
        form_window.configure(bg='#ecf0f1')
        form_window.transient(self.root)
        form_window.grab_set()
        
        # Центрирование окна
        form_window.update_idletasks()
        x = (self.root.winfo_screenwidth() - form_window.winfo_width()) // 2
        y = (self.root.winfo_screenheight() - form_window.winfo_height()) // 2
        form_window.geometry(f"+{x}+{y}")
        
        # Заголовок
        tk.Label(form_window, text=title, font=('Arial', 18, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').pack(pady=20)
        
        # Прокручиваемый фрейм для формы
        canvas = tk.Canvas(form_window, bg='#ecf0f1', highlightthickness=0)
        scrollbar = ttk.Scrollbar(form_window, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#ecf0f1')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=20)
        scrollbar.pack(side="right", fill="y")
        
        # Основной фрейм внутри прокручиваемой области
        main_frame = tk.Frame(scrollable_frame, bg='#ecf0f1')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10)
        
        # Переменные для формы
        title_var = tk.StringVar()
        content_var = tk.StringVar()
        date_var = tk.StringVar()
        author_var = tk.StringVar()
        category_var = tk.StringVar()
        
        # Если редактирование, загружаем данные
        if news_id:
            self.cursor.execute("SELECT * FROM Новости WHERE id = ?", (news_id,))
            news = self.cursor.fetchone()
            if news:
                title_var.set(news[1])
                content_var.set(news[2])
                date_var.set(news[3])
                author_var.set(news[4])
                category_var.set(news[5] if news[5] else "Общие")
        
        # Списки для выпадающих списков
        categories = ["События", "Нормативы", "Объявления", "Набор", "Достижения", "Новости", "Награды", "Общие"]
        
        # Поля формы
        row = 0
        
        # Заголовок
        tk.Label(main_frame, text="Заголовок*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        title_entry = tk.Entry(main_frame, textvariable=title_var, font=('Arial', 11), 
                            width=40, bg='white')
        title_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Автор
        tk.Label(main_frame, text="Автор*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        author_entry = tk.Entry(main_frame, textvariable=author_var, font=('Arial', 11), 
                            width=40, bg='white')
        author_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Категория
        tk.Label(main_frame, text="Категория*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        category_combo = ttk.Combobox(main_frame, textvariable=category_var, 
                                values=categories, font=('Arial', 11), state="readonly")
        category_combo.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        if category_var.get():
            category_combo.set(category_var.get())
        row += 1
        
        # Дата
        tk.Label(main_frame, text="Дата публикации*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        
        date_frame = tk.Frame(main_frame, bg='#ecf0f1')
        date_frame.grid(row=row, column=1, sticky='ew', pady=8)
        
        date_entry = tk.Entry(date_frame, textvariable=date_var, font=('Arial', 11), 
                        width=15, bg='white')
        date_entry.pack(side=tk.LEFT, ipady=5)
        
        tk.Label(date_frame, text="(ГГГГ-ММ-ДД)", font=('Arial', 9), 
                bg='#ecf0f1', fg='#7f8c8d').pack(side=tk.LEFT, padx=5)
        
        # Кнопка для установки текущей даты
        def set_current_date():
            current_date = datetime.now().strftime('%Y-%m-%d')
            date_var.set(current_date)
        
        current_date_btn = tk.Button(date_frame, text="Сегодня", 
                                bg='#8BB4C7', fg='white', font=('Arial', 9),
                                command=set_current_date, padx=5, pady=2)
        current_date_btn.pack(side=tk.LEFT, padx=5)
        row += 1
        
        # Содержание
        tk.Label(main_frame, text="Содержание*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='nw', pady=8)
        content_text = tk.Text(main_frame, height=12, width=50, font=('Arial', 11), 
                        wrap=tk.WORD, bg='white')
        content_text.grid(row=row, column=1, sticky='ew', pady=8)
        if content_var.get():
            content_text.insert('1.0', content_var.get())
        row += 1
        
        # Кнопки
        button_frame = tk.Frame(main_frame, bg='#ecf0f1')
        button_frame.grid(row=row, column=0, columnspan=2, pady=30)
        
        def save_news():
            """Сохранение данных новости"""
            try:
                # Получение данных из полей
                title = title_var.get().strip()
                author = author_var.get().strip()
                category = category_var.get().strip()
                date = date_var.get().strip()
                content = content_text.get('1.0', 'end-1c').strip()
                
                # Валидация обязательных полей
                if not all([title, author, category, date, content]):
                    messagebox.showerror("Ошибка", "Пожалуйста, заполните все обязательные поля (*)")
                    return
                
                # Проверка формата даты
                try:
                    datetime.strptime(date, '%Y-%m-%d')
                except ValueError:
                    messagebox.showerror("Ошибка", "Неверный формат даты. Используйте ГГГГ-ММ-ДД")
                    return
                
                if news_id:
                    # Обновление существующей новости
                    self.cursor.execute("""
                        UPDATE Новости 
                        SET Заголовок=?, Содержание=?, ДатаПубликации=?, Автор=?, Категория=?
                        WHERE id=?
                    """, (title, content, date, author, category, news_id))
                    messagebox.showinfo("Успех", "Новость обновлена!")
                else:
                    # Добавление новой новости
                    self.cursor.execute("""
                        INSERT INTO Новости (Заголовок, Содержание, ДатаПубликации, Автор, Категория)
                        VALUES (?, ?, ?, ?, ?)
                    """, (title, content, date, author, category))
                    messagebox.showinfo("Успех", "Новость добавлена!")
                
                self.conn.commit()
                form_window.destroy()
                self.show_news()  # Обновляем список
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Произошла ошибка: {str(e)}")
        
        def delete_news():
            """Удаление новости"""
            if news_id and messagebox.askyesno("Подтверждение", 
                "Вы уверены, что хотите удалить эту новость?\nЭто действие нельзя отменить."):
                
                try:
                    # Удаляем новость
                    self.cursor.execute("DELETE FROM Новости WHERE id = ?", (news_id,))
                    self.conn.commit()
                    
                    messagebox.showinfo("Успех", "Новость удалена!")
                    form_window.destroy()
                    self.show_news()  # Обновляем список
                    
                except Exception as e:
                    messagebox.showerror("Ошибка", f"Произошла ошибка при удалении: {str(e)}")
        
        # Кнопка сохранения
        save_btn = tk.Button(button_frame, text="Сохранить", 
                        bg='#176876', fg='white', font=('Arial', 12, 'bold'),
                        command=save_news, padx=20, pady=10)
        save_btn.pack(side=tk.LEFT, padx=10)
        
        # Кнопка отмены
        cancel_btn = tk.Button(button_frame, text="❌ Отмена", 
                            bg='#8BB4C7', fg='white', font=('Arial', 12, 'bold'),
                            command=form_window.destroy, padx=20, pady=10)
        cancel_btn.pack(side=tk.LEFT, padx=10)
        
        # Настройка веса колонок для растягивания
        main_frame.columnconfigure(1, weight=1)
        
        # Фокус на первое поле
        title_entry.focus_set()
        
        # Обработка нажатия Enter для сохранения
        def on_enter(event):
            save_news()
        
        form_window.bind('<Return>', on_enter)

    def delete_news(self, news_id):
        """Удаление новости через диалоговое окно"""
        if messagebox.askyesno("Подтверждение удаления", 
            "Вы уверены, что хотите удалить эту новость?\nЭто действие нельзя отменить."):
            
            try:
                # Получаем заголовок новости для сообщения
                self.cursor.execute("SELECT Заголовок FROM Новости WHERE id = ?", (news_id,))
                news_title = self.cursor.fetchone()[0]
                
                # Удаляем новость
                self.cursor.execute("DELETE FROM Новости WHERE id = ?", (news_id,))
                self.conn.commit()
                
                messagebox.showinfo("Успех", f"Новость '{news_title}' удалена!")
                self.show_news()  # Обновляем список
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Произошла ошибка при удалении: {str(e)}")
    def add_news(self):
        """Добавление новой новости"""
        self.news_form_window("Добавить новость", None)

    def edit_news(self, news_id):
        """Редактирование существующей новости"""
        self.news_form_window("Редактировать новость", news_id)

    def news_form_window(self, title, news_id=None):
        """Окно формы для добавления/редактирования новости"""
        form_window = tk.Toplevel(self.root)
        form_window.title(title)
        form_window.geometry("600x600")
        form_window.configure(bg='#ecf0f1')
        form_window.transient(self.root)
        form_window.grab_set()
        
        # Центрирование окна
        form_window.update_idletasks()
        x = (self.root.winfo_screenwidth() - form_window.winfo_width()) // 2
        y = (self.root.winfo_screenheight() - form_window.winfo_height()) // 2
        form_window.geometry(f"+{x}+{y}")
        
        # Заголовок
        tk.Label(form_window, text=title, font=('Arial', 18, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').pack(pady=20)
        
        # Прокручиваемый фрейм для формы
        canvas = tk.Canvas(form_window, bg='#ecf0f1', highlightthickness=0)
        scrollbar = ttk.Scrollbar(form_window, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#ecf0f1')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=20)
        scrollbar.pack(side="right", fill="y")
        
        # Основной фрейм внутри прокручиваемой области
        main_frame = tk.Frame(scrollable_frame, bg='#ecf0f1')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10)
        
        # Переменные для формы
        title_var = tk.StringVar()
        content_var = tk.StringVar()
        date_var = tk.StringVar()
        author_var = tk.StringVar()
        
        # Если редактирование, загружаем данные
        if news_id:
            self.cursor.execute("SELECT * FROM Новости WHERE id = ?", (news_id,))
            news = self.cursor.fetchone()
            if news:
                title_var.set(news[1])
                content_var.set(news[2])
                date_var.set(news[3])
                author_var.set(news[4])
        
        # Поля формы
        row = 0
        
        # Заголовок
        tk.Label(main_frame, text="Заголовок*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        title_entry = tk.Entry(main_frame, textvariable=title_var, font=('Arial', 11), 
                            width=40, bg='white')
        title_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Автор
        tk.Label(main_frame, text="Автор*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        author_entry = tk.Entry(main_frame, textvariable=author_var, font=('Arial', 11), 
                            width=40, bg='white')
        author_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Дата
        tk.Label(main_frame, text="Дата публикации*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        
        date_frame = tk.Frame(main_frame, bg='#ecf0f1')
        date_frame.grid(row=row, column=1, sticky='ew', pady=8)
        
        date_entry = tk.Entry(date_frame, textvariable=date_var, font=('Arial', 11), 
                        width=15, bg='white')
        date_entry.pack(side=tk.LEFT, ipady=5)
        
        tk.Label(date_frame, text="(ГГГГ-ММ-ДД)", font=('Arial', 9), 
                bg='#ecf0f1', fg='#7f8c8d').pack(side=tk.LEFT, padx=5)
        
        # Кнопка для установки текущей даты
        def set_current_date():
            current_date = datetime.now().strftime('%Y-%m-%d')
            date_var.set(current_date)
        
        current_date_btn = tk.Button(date_frame, text="Сегодня", 
                                bg='#8BB4C7', fg='white', font=('Arial', 9),
                                command=set_current_date, padx=5, pady=2)
        current_date_btn.pack(side=tk.LEFT, padx=5)
        row += 1
        
        # Содержание
        tk.Label(main_frame, text="Содержание*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='nw', pady=8)
        content_text = tk.Text(main_frame, height=12, width=50, font=('Arial', 11), 
                        wrap=tk.WORD, bg='white')
        content_text.grid(row=row, column=1, sticky='ew', pady=8)
        if content_var.get():
            content_text.insert('1.0', content_var.get())
        row += 1
        
        # Кнопки
        button_frame = tk.Frame(main_frame, bg='#ecf0f1')
        button_frame.grid(row=row, column=0, columnspan=2, pady=30)
        
        def save_news():
            """Сохранение данных новости"""
            try:
                # Получение данных из полей
                title = title_var.get().strip()
                author = author_var.get().strip()
                date = date_var.get().strip()
                content = content_text.get('1.0', 'end-1c').strip()
                
                # Валидация обязательных полей
                if not all([title, author, date, content]):
                    messagebox.showerror("Ошибка", "Пожалуйста, заполните все обязательные поля (*)")
                    return
                
                # Проверка формата даты
                try:
                    datetime.strptime(date, '%Y-%m-%d')
                except ValueError:
                    messagebox.showerror("Ошибка", "Неверный формат даты. Используйте ГГГГ-ММ-ДД")
                    return
                
                if news_id:
                    # Обновление существующей новости
                    self.cursor.execute("""
                        UPDATE Новости 
                        SET Заголовок=?, Содержание=?, ДатаПубликации=?, Автор=?
                        WHERE id=?
                    """, (title, content, date, author, news_id))
                    messagebox.showinfo("Успех", "Новость обновлена!")
                else:
                    # Добавление новой новости
                    self.cursor.execute("""
                        INSERT INTO Новости (Заголовок, Содержание, ДатаПубликации, Автор)
                        VALUES (?, ?, ?, ?)
                    """, (title, content, date, author))
                    messagebox.showinfo("Успех", "Новость добавлена!")
                
                self.conn.commit()
                form_window.destroy()
                self.show_news()  # Обновляем список
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Произошла ошибка: {str(e)}")
        
        def delete_news():
            """Удаление новости"""
            if news_id and messagebox.askyesno("Подтверждение", 
                "Вы уверены, что хотите удалить эту новость?\nЭто действие нельзя отменить."):
                
                try:
                    # Удаляем новость
                    self.cursor.execute("DELETE FROM Новости WHERE id = ?", (news_id,))
                    self.conn.commit()
                    
                    messagebox.showinfo("Успех", "Новость удалена!")
                    form_window.destroy()
                    self.show_news()  # Обновляем список
                    
                except Exception as e:
                    messagebox.showerror("Ошибка", f"Произошла ошибка при удалении: {str(e)}")
        
        # Кнопка сохранения
        save_btn = tk.Button(button_frame, text="Сохранить", 
                        bg='#176876', fg='white', font=('Arial', 12, 'bold'),
                        command=save_news, padx=20, pady=10)
        save_btn.pack(side=tk.LEFT, padx=10)
        
        # Кнопка отмены
        cancel_btn = tk.Button(button_frame, text="❌ Отмена", 
                            bg='#8BB4C7', fg='white', font=('Arial', 12, 'bold'),
                            command=form_window.destroy, padx=20, pady=10)
        cancel_btn.pack(side=tk.LEFT, padx=10)
        
        # Настройка веса колонок для растягивания
        main_frame.columnconfigure(1, weight=1)
        
        # Фокус на первое поле
        title_entry.focus_set()
        
        # Обработка нажатия Enter для сохранения
        def on_enter(event):
            save_news()
        
        form_window.bind('<Return>', on_enter)

    def delete_news(self, news_id):
        """Удаление новости через диалоговое окно"""
        if messagebox.askyesno("Подтверждение удаления", 
            "Вы уверены, что хотите удалить эту новость?\nЭто действие нельзя отменить."):
            
            try:
                # Получаем заголовок новости для сообщения
                self.cursor.execute("SELECT Заголовок FROM Новости WHERE id = ?", (news_id,))
                news_title = self.cursor.fetchone()[0]
                
                # Удаляем новость
                self.cursor.execute("DELETE FROM Новости WHERE id = ?", (news_id,))
                self.conn.commit()
                
                messagebox.showinfo("Успех", f"Новость '{news_title}' удалена!")
                self.show_news()  # Обновляем список
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Произошла ошибка при удалении: {str(e)}")
    def add_news(self):
        """Добавление новой новости"""
        self.news_form_window("Добавить новость", None)

    def edit_news(self, news_id):
        """Редактирование существующей новости"""
        self.news_form_window("Редактировать новость", news_id)

    def news_form_window(self, title, news_id=None):
        """Окно формы для добавления/редактирования новости"""
        form_window = tk.Toplevel(self.root)
        form_window.title(title)
        form_window.geometry("600x600")
        form_window.configure(bg='#ecf0f1')
        form_window.transient(self.root)
        form_window.grab_set()
        
        # Центрирование окна
        form_window.update_idletasks()
        x = (self.root.winfo_screenwidth() - form_window.winfo_width()) // 2
        y = (self.root.winfo_screenheight() - form_window.winfo_height()) // 2
        form_window.geometry(f"+{x}+{y}")
        
        # Заголовок
        tk.Label(form_window, text=title, font=('Arial', 18, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').pack(pady=20)
        
        # Прокручиваемый фрейм для формы
        canvas = tk.Canvas(form_window, bg='#ecf0f1', highlightthickness=0)
        scrollbar = ttk.Scrollbar(form_window, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#ecf0f1')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=20)
        scrollbar.pack(side="right", fill="y")
        
        # Основной фрейм внутри прокручиваемой области
        main_frame = tk.Frame(scrollable_frame, bg='#ecf0f1')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10)
        
        # Переменные для формы
        title_var = tk.StringVar()
        content_var = tk.StringVar()
        date_var = tk.StringVar()
        author_var = tk.StringVar()
        
        # Если редактирование, загружаем данные
        if news_id:
            self.cursor.execute("SELECT * FROM Новости WHERE id = ?", (news_id,))
            news = self.cursor.fetchone()
            if news:
                title_var.set(news[1])
                content_var.set(news[2])
                date_var.set(news[3])
                author_var.set(news[4])
        
        # Поля формы
        row = 0
        
        # Заголовок
        tk.Label(main_frame, text="Заголовок*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        title_entry = tk.Entry(main_frame, textvariable=title_var, font=('Arial', 11), 
                            width=40, bg='white')
        title_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Автор
        tk.Label(main_frame, text="Автор*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        author_entry = tk.Entry(main_frame, textvariable=author_var, font=('Arial', 11), 
                            width=40, bg='white')
        author_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Дата
        tk.Label(main_frame, text="Дата публикации*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        
        date_frame = tk.Frame(main_frame, bg='#ecf0f1')
        date_frame.grid(row=row, column=1, sticky='ew', pady=8)
        
        date_entry = tk.Entry(date_frame, textvariable=date_var, font=('Arial', 11), 
                        width=15, bg='white')
        date_entry.pack(side=tk.LEFT, ipady=5)
        
        tk.Label(date_frame, text="(ГГГГ-ММ-ДД)", font=('Arial', 9), 
                bg='#ecf0f1', fg='#7f8c8d').pack(side=tk.LEFT, padx=5)
        
        # Кнопка для установки текущей даты
        def set_current_date():
            current_date = datetime.now().strftime('%Y-%m-%d')
            date_var.set(current_date)
        
        current_date_btn = tk.Button(date_frame, text="Сегодня", 
                                bg='#8BB4C7', fg='white', font=('Arial', 9),
                                command=set_current_date, padx=5, pady=2)
        current_date_btn.pack(side=tk.LEFT, padx=5)
        row += 1
        
        # Содержание
        tk.Label(main_frame, text="Содержание*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='nw', pady=8)
        content_text = tk.Text(main_frame, height=12, width=50, font=('Arial', 11), 
                        wrap=tk.WORD, bg='white')
        content_text.grid(row=row, column=1, sticky='ew', pady=8)
        if content_var.get():
            content_text.insert('1.0', content_var.get())
        row += 1
        
        # Кнопки
        button_frame = tk.Frame(main_frame, bg='#ecf0f1')
        button_frame.grid(row=row, column=0, columnspan=2, pady=30)
        
        def save_news():
            """Сохранение данных новости"""
            try:
                # Получение данных из полей
                title = title_var.get().strip()
                author = author_var.get().strip()
                date = date_var.get().strip()
                content = content_text.get('1.0', 'end-1c').strip()
                
                # Валидация обязательных полей
                if not all([title, author, date, content]):
                    messagebox.showerror("Ошибка", "Пожалуйста, заполните все обязательные поля (*)")
                    return
                
                # Проверка формата даты
                try:
                    datetime.strptime(date, '%Y-%m-%d')
                except ValueError:
                    messagebox.showerror("Ошибка", "Неверный формат даты. Используйте ГГГГ-ММ-ДД")
                    return
                
                if news_id:
                    # Обновление существующей новости
                    self.cursor.execute("""
                        UPDATE Новости 
                        SET Заголовок=?, Содержание=?, ДатаПубликации=?, Автор=?
                        WHERE id=?
                    """, (title, content, date, author, news_id))
                    messagebox.showinfo("Успех", "Новость обновлена!")
                else:
                    # Добавление новой новости
                    self.cursor.execute("""
                        INSERT INTO Новости (Заголовок, Содержание, ДатаПубликации, Автор)
                        VALUES (?, ?, ?, ?)
                    """, (title, content, date, author))
                    messagebox.showinfo("Успех", "Новость добавлена!")
                
                self.conn.commit()
                form_window.destroy()
                self.show_news()  # Обновляем список
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Произошла ошибка: {str(e)}")
        
        def delete_news():
            """Удаление новости"""
            if news_id and messagebox.askyesno("Подтверждение", 
                "Вы уверены, что хотите удалить эту новость?\nЭто действие нельзя отменить."):
                
                try:
                    # Удаляем новость
                    self.cursor.execute("DELETE FROM Новости WHERE id = ?", (news_id,))
                    self.conn.commit()
                    
                    messagebox.showinfo("Успех", "Новость удалена!")
                    form_window.destroy()
                    self.show_news()  # Обновляем список
                    
                except Exception as e:
                    messagebox.showerror("Ошибка", f"Произошла ошибка при удалении: {str(e)}")
        
        # Кнопка сохранения
        save_btn = tk.Button(button_frame, text="Сохранить", 
                        bg='#176876', fg='white', font=('Arial', 12, 'bold'),
                        command=save_news, padx=20, pady=10)
        save_btn.pack(side=tk.LEFT, padx=10)
        
        # Кнопка отмены
        cancel_btn = tk.Button(button_frame, text="❌ Отмена", 
                            bg='#8BB4C7', fg='white', font=('Arial', 12, 'bold'),
                            command=form_window.destroy, padx=20, pady=10)
        cancel_btn.pack(side=tk.LEFT, padx=10)
        
        # Настройка веса колонок для растягивания
        main_frame.columnconfigure(1, weight=1)
        
        # Фокус на первое поле
        title_entry.focus_set()
        
        # Обработка нажатия Enter для сохранения
        def on_enter(event):
            save_news()
        
        form_window.bind('<Return>', on_enter)

    def delete_news(self, news_id):
        """Удаление новости через диалоговое окно"""
        if messagebox.askyesno("Подтверждение удаления", 
            "Вы уверены, что хотите удалить эту новость?\nЭто действие нельзя отменить."):
            
            try:
                # Получаем заголовок новости для сообщения
                self.cursor.execute("SELECT Заголовок FROM Новости WHERE id = ?", (news_id,))
                news_title = self.cursor.fetchone()[0]
                
                # Удаляем новость
                self.cursor.execute("DELETE FROM Новости WHERE id = ?", (news_id,))
                self.conn.commit()
                
                messagebox.showinfo("Успех", f"Новость '{news_title}' удалена!")
                self.show_news()  # Обновляем список
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Произошла ошибка при удалении: {str(e)}")
    def add_news(self):
        """Добавление новой новости"""
        self.news_form_window("Добавить новость", None)

    def edit_news(self, news_id):
        """Редактирование существующей новости"""
        self.news_form_window("Редактировать новость", news_id)

    def news_form_window(self, title, news_id=None):
        """Окно формы для добавления/редактирования новости"""
        form_window = tk.Toplevel(self.root)
        form_window.title(title)
        form_window.geometry("600x700")
        form_window.configure(bg='#ecf0f1')
        form_window.transient(self.root)
        form_window.grab_set()
        
        # Центрирование окна
        form_window.update_idletasks()
        x = (self.root.winfo_screenwidth() - form_window.winfo_width()) // 2
        y = (self.root.winfo_screenheight() - form_window.winfo_height()) // 2
        form_window.geometry(f"+{x}+{y}")
        
        # Заголовок
        tk.Label(form_window, text=title, font=('Arial', 18, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').pack(pady=20)
        
        # Прокручиваемый фрейм для формы
        canvas = tk.Canvas(form_window, bg='#ecf0f1', highlightthickness=0)
        scrollbar = ttk.Scrollbar(form_window, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#ecf0f1')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=20)
        scrollbar.pack(side="right", fill="y")
        
        # Основной фрейм внутри прокручиваемой области
        main_frame = tk.Frame(scrollable_frame, bg='#ecf0f1')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10)
        
        # Переменные для формы
        title_var = tk.StringVar()
        content_var = tk.StringVar()
        date_var = tk.StringVar()
        author_var = tk.StringVar()
        category_var = tk.StringVar()
        
        # Если редактирование, загружаем данные
        if news_id:
            self.cursor.execute("SELECT * FROM Новости WHERE id = ?", (news_id,))
            news = self.cursor.fetchone()
            if news:
                title_var.set(news[1])
                content_var.set(news[2])
                date_var.set(news[3])
                author_var.set(news[4])
                category_var.set(news[5] if news[5] else "Общие")
        
        # Списки для выпадающих списков
        categories = ["События", "Нормативы", "Объявления", "Набор", "Достижения", "Новости", "Награды", "Общие"]
        
        # Поля формы
        row = 0
        
        # Заголовок
        tk.Label(main_frame, text="Заголовок*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        title_entry = tk.Entry(main_frame, textvariable=title_var, font=('Arial', 11), 
                            width=40, bg='white')
        title_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Категория
        tk.Label(main_frame, text="Категория*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        category_combo = ttk.Combobox(main_frame, textvariable=category_var, 
                                values=categories, font=('Arial', 11), state="readonly")
        category_combo.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        if category_var.get():
            category_combo.set(category_var.get())
        row += 1
        
        # Автор
        tk.Label(main_frame, text="Автор*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        author_entry = tk.Entry(main_frame, textvariable=author_var, font=('Arial', 11), 
                            width=40, bg='white')
        author_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Дата
        tk.Label(main_frame, text="Дата публикации*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        
        date_frame = tk.Frame(main_frame, bg='#ecf0f1')
        date_frame.grid(row=row, column=1, sticky='ew', pady=8)
        
        date_entry = tk.Entry(date_frame, textvariable=date_var, font=('Arial', 11), 
                        width=15, bg='white')
        date_entry.pack(side=tk.LEFT, ipady=5)
        
        tk.Label(date_frame, text="(ГГГГ-ММ-ДД)", font=('Arial', 9), 
                bg='#ecf0f1', fg='#7f8c8d').pack(side=tk.LEFT, padx=5)
        
        # Кнопка для установки текущей даты
        def set_current_date():
            current_date = datetime.now().strftime('%Y-%m-%d')
            date_var.set(current_date)
        
        current_date_btn = tk.Button(date_frame, text="Сегодня", 
                                bg='#8BB4C7', fg='white', font=('Arial', 9),
                                command=set_current_date, padx=5, pady=2)
        current_date_btn.pack(side=tk.LEFT, padx=5)
        row += 1
        
        # Содержание
        tk.Label(main_frame, text="Содержание*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='nw', pady=8)
        content_text = tk.Text(main_frame, height=15, width=50, font=('Arial', 11), 
                        wrap=tk.WORD, bg='white')
        content_text.grid(row=row, column=1, sticky='ew', pady=8)
        if content_var.get():
            content_text.insert('1.0', content_var.get())
        row += 1
        
        # Кнопки
        button_frame = tk.Frame(main_frame, bg='#ecf0f1')
        button_frame.grid(row=row, column=0, columnspan=2, pady=30)
        
        def save_news():
            """Сохранение данных новости"""
            try:
                # Получение данных из полей
                title = title_var.get().strip()
                category = category_var.get().strip()
                author = author_var.get().strip()
                date = date_var.get().strip()
                content = content_text.get('1.0', 'end-1c').strip()
                
                # Валидация обязательных полей
                if not all([title, category, author, date, content]):
                    messagebox.showerror("Ошибка", "Пожалуйста, заполните все обязательные поля (*)")
                    return
                
                # Проверка формата даты
                try:
                    datetime.strptime(date, '%Y-%m-%d')
                except ValueError:
                    messagebox.showerror("Ошибка", "Неверный формат даты. Используйте ГГГГ-ММ-ДД")
                    return
                
                if news_id:
                    # Обновление существующей новости
                    self.cursor.execute("""
                        UPDATE Новости 
                        SET Заголовок=?, Содержание=?, ДатаПубликации=?, Автор=?, Категория=?
                        WHERE id=?
                    """, (title, content, date, author, category, news_id))
                    messagebox.showinfo("Успех", "Новость обновлена!")
                else:
                    # Добавление новой новости
                    self.cursor.execute("""
                        INSERT INTO Новости (Заголовок, Содержание, ДатаПубликации, Автор, Категория)
                        VALUES (?, ?, ?, ?, ?)
                    """, (title, content, date, author, category))
                    messagebox.showinfo("Успех", "Новость добавлена!")
                
                self.conn.commit()
                form_window.destroy()
                self.show_news()  # Обновляем список
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Произошла ошибка: {str(e)}")
        
        def delete_news():
            """Удаление новости"""
            if news_id and messagebox.askyesno("Подтверждение", 
                "Вы уверены, что хотите удалить эту новость?\nЭто действие нельзя отменить."):
                
                try:
                    # Удаляем новость
                    self.cursor.execute("DELETE FROM Новости WHERE id = ?", (news_id,))
                    self.conn.commit()
                    
                    messagebox.showinfo("Успех", "Новость удалена!")
                    form_window.destroy()
                    self.show_news()  # Обновляем список
                    
                except Exception as e:
                    messagebox.showerror("Ошибка", f"Произошла ошибка при удалении: {str(e)}")
        
        # Кнопка сохранения
        save_btn = tk.Button(button_frame, text="Сохранить", 
                        bg='#176876', fg='white', font=('Arial', 12, 'bold'),
                        command=save_news, padx=20, pady=10)
        save_btn.pack(side=tk.LEFT, padx=10)
        
        # Кнопка отмены
        cancel_btn = tk.Button(button_frame, text="❌ Отмена", 
                            bg='#8BB4C7', fg='white', font=('Arial', 12, 'bold'),
                            command=form_window.destroy, padx=20, pady=10)
        cancel_btn.pack(side=tk.LEFT, padx=10)
        
        # Настройка веса колонок для растягивания
        main_frame.columnconfigure(1, weight=1)
        
        # Фокус на первое поле
        title_entry.focus_set()
        
        # Обработка нажатия Enter для сохранения
        def on_enter(event):
            save_news()
        
        form_window.bind('<Return>', on_enter)

    def delete_news(self, news_id):
        """Удаление новости через диалоговое окно"""
        if messagebox.askyesno("Подтверждение удаления", 
            "Вы уверены, что хотите удалить эту новость?\nЭто действие нельзя отменить."):
            
            try:
                # Получаем заголовок новости для сообщения
                self.cursor.execute("SELECT Заголовок FROM Новости WHERE id = ?", (news_id,))
                news_title = self.cursor.fetchone()[0]
                
                # Удаляем новость
                self.cursor.execute("DELETE FROM Новости WHERE id = ?", (news_id,))
                self.conn.commit()
                
                messagebox.showinfo("Успех", f"Новость '{news_title}' удалена!")
                self.show_news()  # Обновляем список
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Произошла ошибка при удалении: {str(e)}")
    
    def clear_content_area(self):
        """Очистка области контента"""
        for widget in self.content_area.winfo_children():
            widget.destroy()
    
    # Методы для добавления/редактирования данных (заглушки)
        # ДОБАВИТЬ вместо заглушек:
    def add_athlete(self):
        """Добавление нового спортсмена"""
        self.athlete_form_window("Добавить спортсмена", None)
    
    def edit_athlete(self, athlete_id):
        """Редактирование существующего спортсмена"""
        self.athlete_form_window("Редактировать спортсмена", athlete_id)
    
    def delete_athlete(self, athlete_id):
        """Удаление спортсмена через диалоговое окно"""
        if messagebox.askyesno("Подтверждение удаления", 
            "Вы уверены, что хотите удалить этого спортсмена?\nЭто действие нельзя отменить."):
            
            try:
                # Проверяем, есть ли связанные результаты
                self.cursor.execute("SELECT COUNT(*) FROM Результаты WHERE ID_Спортсмена = ?", (athlete_id,))
                result_count = self.cursor.fetchone()[0]
                
                if result_count > 0:
                    if not messagebox.askyesno("Предупреждение", 
                        f"У спортсмена есть {result_count} результатов. Удалить все связанные данные?"):
                        return
                    # Удаляем связанные результаты
                    self.cursor.execute("DELETE FROM Результаты WHERE ID_Спортсмена = ?", (athlete_id,))
                
                # Получаем имя спортсмена для сообщения
                self.cursor.execute("SELECT ФИО FROM Спортсмены WHERE id = ?", (athlete_id,))
                athlete_name = self.cursor.fetchone()[0]
                
                # Удаляем спортсмена
                self.cursor.execute("DELETE FROM Спортсмены WHERE id = ?", (athlete_id,))
                self.conn.commit()
                
                messagebox.showinfo("Успех", f"Спортсмен {athlete_name} удален!")
                self.show_athletes()  # Обновляем список
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Произошла ошибка при удалении: {str(e)}")
    
    #def add_competition(self):
        #messagebox.showinfo("Информация", "Функция добавления соревнования")
    
    #def edit_competition(self, id):
        #messagebox.showinfo("Информация", f"Редактирование соревнования ID: {id}")
    
    #def delete_competition(self, id):
        #if messagebox.askyesno("Подтверждение", "Удалить соревнование?"):
            #messagebox.showinfo("Информация", f"Соревнование ID: {id} удалено")
    
    def add_standard(self):
        """Добавление нового норматива"""
        self.standard_form_window("Добавить норматив", None)

    def edit_standard(self, standard_id):
        """Редактирование существующего норматива"""
        self.standard_form_window("Редактировать норматив", standard_id)

    def standard_form_window(self, title, standard_id=None):
        """Окно формы для добавления/редактирования норматива"""
        form_window = tk.Toplevel(self.root)
        form_window.title(title)
        form_window.geometry("550x650")
        form_window.configure(bg='#ecf0f1')
        form_window.transient(self.root)
        form_window.grab_set()
        
        # Центрирование окна
        form_window.update_idletasks()
        x = (self.root.winfo_screenwidth() - form_window.winfo_width()) // 2
        y = (self.root.winfo_screenheight() - form_window.winfo_height()) // 2
        form_window.geometry(f"+{x}+{y}")
        
        # Заголовок
        tk.Label(form_window, text=title, font=('Arial', 18, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').pack(pady=20)
        
        # Прокручиваемый фрейм для формы
        canvas = tk.Canvas(form_window, bg='#ecf0f1', highlightthickness=0)
        scrollbar = ttk.Scrollbar(form_window, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#ecf0f1')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=20)
        scrollbar.pack(side="right", fill="y")
        
        # Основной фрейм внутри прокручиваемой области
        main_frame = tk.Frame(scrollable_frame, bg='#ecf0f1')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10)
        
        # Переменные для формы
        sport_type_var = tk.StringVar()
        rank_var = tk.StringVar()
        exercise_var = tk.StringVar()
        min_value_var = tk.StringVar()
        max_value_var = tk.StringVar()
        unit_var = tk.StringVar()
        description_var = tk.StringVar()
        
        # Если редактирование, загружаем данные
        if standard_id:
            self.cursor.execute("SELECT * FROM Нормативы WHERE id = ?", (standard_id,))
            standard = self.cursor.fetchone()
            if standard:
                sport_type_var.set(standard[1])
                rank_var.set(standard[2])
                exercise_var.set(standard[3])
                min_value_var.set(str(standard[4]))
                max_value_var.set(str(standard[5]))
                unit_var.set(standard[6])
                description_var.set(standard[7] if standard[7] else "")
        
        # Списки для выпадающих списков
        sport_types = ["Плавание", "Легкая атлетика", "Футбол", "Гимнастика", "Бокс", "Баскетбол", "Волейбол", "Теннис"]
        ranks = ["Новичок", "3 юношеский", "2 юношеский", "1 юношеский", "3 взрослый", "2 взрослый", "1 взрослый", "КМС", "МС", "МСМК"]
        units = ["секунды", "мин", "м", "см", "кг", "раз", "баллы", "очки"]
        
        # Поля формы
        row = 0
        
        # Вид спорта
        tk.Label(main_frame, text="Вид спорта*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        sport_type_combo = ttk.Combobox(main_frame, textvariable=sport_type_var, 
                                    values=sport_types, font=('Arial', 11), state="readonly")
        sport_type_combo.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        if sport_type_var.get():
            sport_type_combo.set(sport_type_var.get())
        row += 1
        
        # Разряд
        tk.Label(main_frame, text="Разряд*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        rank_combo = ttk.Combobox(main_frame, textvariable=rank_var, 
                                values=ranks, font=('Arial', 11), state="readonly")
        rank_combo.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        if rank_var.get():
            rank_combo.set(rank_var.get())
        row += 1
        
        # Упражнение
        tk.Label(main_frame, text="Упражнение*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        exercise_entry = tk.Entry(main_frame, textvariable=exercise_var, font=('Arial', 11), 
                                width=30, bg='white')
        exercise_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Минимальное значение
        tk.Label(main_frame, text="Мин. значение*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        min_value_entry = tk.Entry(main_frame, textvariable=min_value_var, font=('Arial', 11), 
                                width=30, bg='white')
        min_value_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Максимальное значение
        tk.Label(main_frame, text="Макс. значение*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        max_value_entry = tk.Entry(main_frame, textvariable=max_value_var, font=('Arial', 11), 
                                width=30, bg='white')
        max_value_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Единица измерения
        tk.Label(main_frame, text="Единица измерения*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        unit_combo = ttk.Combobox(main_frame, textvariable=unit_var, 
                                values=units, font=('Arial', 11))
        unit_combo.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        if unit_var.get():
            unit_combo.set(unit_var.get())
        row += 1
        
        # Описание
        tk.Label(main_frame, text="Описание", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='nw', pady=8)
        description_text = tk.Text(main_frame, height=6, width=40, font=('Arial', 11), 
                                wrap=tk.WORD, bg='white')
        description_text.grid(row=row, column=1, sticky='ew', pady=8)
        if description_var.get():
            description_text.insert('1.0', description_var.get())
        row += 1
        
        # Кнопки
        button_frame = tk.Frame(main_frame, bg='#ecf0f1')
        button_frame.grid(row=row, column=0, columnspan=2, pady=30)
        
        def save_standard():
            """Сохранение данных норматива"""
            try:
                # Получение данных из полей
                sport_type = sport_type_var.get().strip()
                rank = rank_var.get().strip()
                exercise = exercise_var.get().strip()
                min_value = min_value_var.get().strip()
                max_value = max_value_var.get().strip()
                unit = unit_var.get().strip()
                description = description_text.get('1.0', 'end-1c').strip()
                
                # Валидация обязательных полей
                if not all([sport_type, rank, exercise, min_value, max_value, unit]):
                    messagebox.showerror("Ошибка", "Пожалуйста, заполните все обязательные поля (*)")
                    return
                
                # Проверка числовых полей
                try:
                    min_value_float = float(min_value)
                    max_value_float = float(max_value)
                    if min_value_float >= max_value_float:
                        messagebox.showerror("Ошибка", "Минимальное значение должно быть меньше максимального")
                        return
                except ValueError:
                    messagebox.showerror("Ошибка", "Значения должны быть числами")
                    return
                
                if standard_id:
                    # Обновление существующего норматива
                    self.cursor.execute("""
                        UPDATE Нормативы 
                        SET ВидСпорта=?, Разряд=?, Упражнение=?, МинЗначение=?, МаксЗначение=?, ЕдиницаИзмерения=?, Описание=?
                        WHERE id=?
                    """, (sport_type, rank, exercise, min_value_float, max_value_float, unit, description, standard_id))
                    messagebox.showinfo("Успех", "Данные норматива обновлены!")
                else:
                    # Добавление нового норматива
                    self.cursor.execute("""
                        INSERT INTO Нормативы (ВидСпорта, Разряд, Упражнение, МинЗначение, МаксЗначение, ЕдиницаИзмерения, Описание)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (sport_type, rank, exercise, min_value_float, max_value_float, unit, description))
                    messagebox.showinfo("Успех", "Норматив добавлен!")
                
                self.conn.commit()
                form_window.destroy()
                self.show_standards()  # Обновляем список
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Произошла ошибка: {str(e)}")
        
        def delete_standard():
            """Удаление норматива"""
            if standard_id and messagebox.askyesno("Подтверждение", 
                "Вы уверены, что хотите удалить этот норматив?\nЭто действие нельзя отменить."):
                
                try:
                    # Удаляем норматив
                    self.cursor.execute("DELETE FROM Нормативы WHERE id = ?", (standard_id,))
                    self.conn.commit()
                    
                    messagebox.showinfo("Успех", "Норматив удален!")
                    form_window.destroy()
                    self.show_standards()  # Обновляем список
                    
                except Exception as e:
                    messagebox.showerror("Ошибка", f"Произошла ошибка при удалении: {str(e)}")
        
        # Кнопка сохранения
        save_btn = tk.Button(button_frame, text="Сохранить", 
                        bg='#176876', fg='white', font=('Arial', 12, 'bold'),
                        command=save_standard, padx=20, pady=10)
        save_btn.pack(side=tk.LEFT, padx=10)
        
        # Кнопка отмены
        cancel_btn = tk.Button(button_frame, text="❌ Отмена", 
                            bg='#8BB4C7', fg='white', font=('Arial', 12, 'bold'),
                            command=form_window.destroy, padx=20, pady=10)
        cancel_btn.pack(side=tk.LEFT, padx=10)
        
        # Настройка веса колонок для растягивания
        main_frame.columnconfigure(1, weight=1)
        
        # Фокус на первое поле
        sport_type_combo.focus_set()
        
        # Обработка нажатия Enter для сохранения
        def on_enter(event):
            save_standard()
        
        form_window.bind('<Return>', on_enter)

    def delete_standard(self, standard_id):
        """Удаление норматива через диалоговое окно"""
        if messagebox.askyesno("Подтверждение удаления", 
            "Вы уверены, что хотите удалить этот норматив?\nЭто действие нельзя отменить."):
            
            try:
                # Получаем название норматива для сообщения
                self.cursor.execute("SELECT Упражнение FROM Нормативы WHERE id = ?", (standard_id,))
                standard_name = self.cursor.fetchone()[0]
                
                # Удаляем норматив
                self.cursor.execute("DELETE FROM Нормативы WHERE id = ?", (standard_id,))
                self.conn.commit()
                
                messagebox.showinfo("Успех", f"Норматив '{standard_name}' удален!")
                self.show_standards()  # Обновляем список
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Произошла ошибка при удалении: {str(e)}")


    def add_complex(self):
        """Добавление нового спортивного комплекса"""
        self.complex_form_window("Добавить спортивный комплекс", None)

    def edit_complex(self, complex_id):
        """Редактирование существующего спортивного комплекса"""
        self.complex_form_window("Редактировать спортивный комплекс", complex_id)

    def complex_form_window(self, title, complex_id=None):
        """Окно формы для добавления/редактирования спортивного комплекса"""
        form_window = tk.Toplevel(self.root)
        form_window.title(title)
        form_window.geometry("500x600")
        form_window.configure(bg='#ecf0f1')
        form_window.transient(self.root)
        form_window.grab_set()
        
        # Центрирование окна
        form_window.update_idletasks()
        x = (self.root.winfo_screenwidth() - form_window.winfo_width()) // 2
        y = (self.root.winfo_screenheight() - form_window.winfo_height()) // 2
        form_window.geometry(f"+{x}+{y}")
        
        # Заголовок
        tk.Label(form_window, text=title, font=('Arial', 18, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').pack(pady=20)
        
        # Прокручиваемый фрейм для формы
        canvas = tk.Canvas(form_window, bg='#ecf0f1', highlightthickness=0)
        scrollbar = ttk.Scrollbar(form_window, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#ecf0f1')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=20)
        scrollbar.pack(side="right", fill="y")
        
        # Основной фрейм внутри прокручиваемой области
        main_frame = tk.Frame(scrollable_frame, bg='#ecf0f1')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10)
        
        # Переменные для формы
        name_var = tk.StringVar()
        address_var = tk.StringVar()
        phone_var = tk.StringVar()
        director_var = tk.StringVar()
        capacity_var = tk.StringVar()
        facilities_var = tk.StringVar()
        rating_var = tk.StringVar()
        
        # Если редактирование, загружаем данные
        if complex_id:
            self.cursor.execute("SELECT * FROM СпортивныеКомплексы WHERE id = ?", (complex_id,))
            complex_data = self.cursor.fetchone()
            if complex_data:
                name_var.set(complex_data[1])
                address_var.set(complex_data[2])
                phone_var.set(complex_data[3])
                director_var.set(complex_data[4])
                capacity_var.set(str(complex_data[5]))
                facilities_var.set(complex_data[6] if complex_data[6] else "")
                rating_var.set(str(complex_data[7]))
        
        # Поля формы
        row = 0
        
        # Название
        tk.Label(main_frame, text="Название*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        name_entry = tk.Entry(main_frame, textvariable=name_var, font=('Arial', 11), 
                            width=30, bg='white')
        name_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Адрес
        tk.Label(main_frame, text="Адрес*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        address_entry = tk.Entry(main_frame, textvariable=address_var, font=('Arial', 11), 
                            width=30, bg='white')
        address_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Телефон
        tk.Label(main_frame, text="Телефон*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        phone_entry = tk.Entry(main_frame, textvariable=phone_var, font=('Arial', 11), 
                            width=30, bg='white')
        phone_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Директор
        tk.Label(main_frame, text="Директор*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        director_entry = tk.Entry(main_frame, textvariable=director_var, font=('Arial', 11), 
                                width=30, bg='white')
        director_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Вместимость
        tk.Label(main_frame, text="Вместимость*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        capacity_entry = tk.Entry(main_frame, textvariable=capacity_var, font=('Arial', 11), 
                                width=30, bg='white')
        capacity_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Рейтинг
        tk.Label(main_frame, text="Рейтинг*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        rating_entry = tk.Entry(main_frame, textvariable=rating_var, font=('Arial', 11), 
                            width=30, bg='white')
        rating_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Удобства
        tk.Label(main_frame, text="Удобства", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='nw', pady=8)
        facilities_text = tk.Text(main_frame, height=4, width=40, font=('Arial', 11), 
                                wrap=tk.WORD, bg='white')
        facilities_text.grid(row=row, column=1, sticky='ew', pady=8)
        if facilities_var.get():
            facilities_text.insert('1.0', facilities_var.get())
        row += 1
        
        # Кнопки
        button_frame = tk.Frame(main_frame, bg='#ecf0f1')
        button_frame.grid(row=row, column=0, columnspan=2, pady=30)
        
        def save_complex():
            """Сохранение данных комплекса"""
            try:
                # Получение данных из полей
                name = name_var.get().strip()
                address = address_var.get().strip()
                phone = phone_var.get().strip()
                director = director_var.get().strip()
                capacity = capacity_var.get().strip()
                rating = rating_var.get().strip()
                facilities = facilities_text.get('1.0', 'end-1c').strip()
                
                # Валидация обязательных полей
                if not all([name, address, phone, director, capacity, rating]):
                    messagebox.showerror("Ошибка", "Пожалуйста, заполните все обязательные поля (*)")
                    return
                
                # Проверка числовых полей
                try:
                    capacity_int = int(capacity)
                    rating_float = float(rating)
                    if not (0 <= rating_float <= 5):
                        messagebox.showerror("Ошибка", "Рейтинг должен быть от 0 до 5")
                        return
                except ValueError:
                    messagebox.showerror("Ошибка", "Вместимость должна быть целым числом, рейтинг - числом")
                    return
                
                if complex_id:
                    # Обновление существующего комплекса
                    self.cursor.execute("""
                        UPDATE СпортивныеКомплексы 
                        SET Название=?, Адрес=?, Телефон=?, Директор=?, Вместимость=?, Удобства=?, Рейтинг=?
                        WHERE id=?
                    """, (name, address, phone, director, capacity_int, facilities, rating_float, complex_id))
                    messagebox.showinfo("Успех", "Данные комплекса обновлены!")
                else:
                    # Добавление нового комплекса
                    self.cursor.execute("""
                        INSERT INTO СпортивныеКомплексы (Название, Адрес, Телефон, Директор, Вместимость, Удобства, Рейтинг)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (name, address, phone, director, capacity_int, facilities, rating_float))
                    messagebox.showinfo("Успех", "Спортивный комплекс добавлен!")
                
                self.conn.commit()
                form_window.destroy()
                self.show_complexes()  # Обновляем список
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Произошла ошибка: {str(e)}")
        
        def delete_complex():
            """Удаление комплекса"""
            if complex_id and messagebox.askyesno("Подтверждение", 
                "Вы уверены, что хотите удалить этот комплекс?\nЭто действие нельзя отменить."):
                
                try:
                    # Удаляем комплекс
                    self.cursor.execute("DELETE FROM СпортивныеКомплексы WHERE id = ?", (complex_id,))
                    self.conn.commit()
                    
                    messagebox.showinfo("Успех", "Спортивный комплекс удален!")
                    form_window.destroy()
                    self.show_complexes()  # Обновляем список
                    
                except Exception as e:
                    messagebox.showerror("Ошибка", f"Произошла ошибка при удалении: {str(e)}")
        
        # Кнопка сохранения
        save_btn = tk.Button(button_frame, text="Сохранить", 
                        bg='#176876', fg='white', font=('Arial', 12, 'bold'),
                        command=save_complex, padx=20, pady=10)
        save_btn.pack(side=tk.LEFT, padx=10)
        
        # Кнопка отмены
        cancel_btn = tk.Button(button_frame, text="❌ Отмена", 
                            bg='#8BB4C7', fg='white', font=('Arial', 12, 'bold'),
                            command=form_window.destroy, padx=20, pady=10)
        cancel_btn.pack(side=tk.LEFT, padx=10)
        
        # Настройка веса колонок для растягивания
        main_frame.columnconfigure(1, weight=1)
        
        # Фокус на первое поле
        name_entry.focus_set()
        
        # Обработка нажатия Enter для сохранения
        def on_enter(event):
            save_complex()
        
        form_window.bind('<Return>', on_enter)

    def delete_complex(self, complex_id):
        """Удаление спортивного комплекса через диалоговое окно"""
        if messagebox.askyesno("Подтверждение удаления", 
            "Вы уверены, что хотите удалить этот спортивный комплекс?\nЭто действие нельзя отменить."):
            
            try:
                # Получаем название комплекса для сообщения
                self.cursor.execute("SELECT Название FROM СпортивныеКомплексы WHERE id = ?", (complex_id,))
                complex_name = self.cursor.fetchone()[0]
                
                # Удаляем комплекс
                self.cursor.execute("DELETE FROM СпортивныеКомплексы WHERE id = ?", (complex_id,))
                self.conn.commit()
                
                messagebox.showinfo("Успех", f"Спортивный комплекс '{complex_name}' удален!")
                self.show_complexes()  # Обновляем список
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Произошла ошибка при удалении: {str(e)}")
    
    def add_result(self):
        """Добавление нового результата"""
        self.result_form_window("Добавить результат", None)

    def edit_result(self, result_id):
        """Редактирование существующего результата"""
        self.result_form_window("Редактировать результат", result_id)

    def result_form_window(self, title, result_id=None):
        """Окно формы для добавления/редактирования результата"""
        form_window = tk.Toplevel(self.root)
        form_window.title(title)
        form_window.geometry("500x600")
        form_window.configure(bg='#ecf0f1')
        form_window.transient(self.root)
        form_window.grab_set()
        
        # Центрирование окна
        form_window.update_idletasks()
        x = (self.root.winfo_screenwidth() - form_window.winfo_width()) // 2
        y = (self.root.winfo_screenheight() - form_window.winfo_height()) // 2
        form_window.geometry(f"+{x}+{y}")
        
        # Заголовок
        tk.Label(form_window, text=title, font=('Arial', 18, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').pack(pady=20)
        
        # Прокручиваемый фрейм для формы
        canvas = tk.Canvas(form_window, bg='#ecf0f1', highlightthickness=0)
        scrollbar = ttk.Scrollbar(form_window, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#ecf0f1')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=20)
        scrollbar.pack(side="right", fill="y")
        
        # Основной фрейм внутри прокручиваемой области
        main_frame = tk.Frame(scrollable_frame, bg='#ecf0f1')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10)
        
        # Переменные для формы
        athlete_var = tk.StringVar()
        competition_var = tk.StringVar()
        exercise_var = tk.StringVar()
        result_var = tk.StringVar()
        date_var = tk.StringVar()
        place_var = tk.StringVar()
        
        # Получаем списки спортсменов и соревнований
        self.cursor.execute("SELECT id, ФИО FROM Спортсмены")
        athletes = self.cursor.fetchall()
        athlete_dict = {f"{athlete[1]} (ID: {athlete[0]})": athlete[0] for athlete in athletes}
        
        self.cursor.execute("SELECT id, Название FROM Соревнования")
        competitions = self.cursor.fetchall()
        competition_dict = {f"{comp[1]} (ID: {comp[0]})": comp[0] for comp in competitions}
        
        # Если редактирование, загружаем данные
        if result_id:
            self.cursor.execute("""
                SELECT r.ID_Спортсмена, r.ID_Соревнования, r.Упражнение, r.Результат, r.ДатаРезультата, r.Место,
                    s.ФИО, c.Название
                FROM Результаты r
                JOIN Спортсмены s ON r.ID_Спортсмена = s.id
                JOIN Соревнования c ON r.ID_Соревнования = c.id
                WHERE r.id = ?
            """, (result_id,))
            result_data = self.cursor.fetchone()
            if result_data:
                athlete_var.set(f"{result_data[6]} (ID: {result_data[0]})")
                competition_var.set(f"{result_data[7]} (ID: {result_data[1]})")
                exercise_var.set(result_data[2])
                result_var.set(str(result_data[3]))
                date_var.set(result_data[4])
                place_var.set(str(result_data[5]))
        
        # Поля формы
        row = 0
        
        # Спортсмен
        tk.Label(main_frame, text="Спортсмен*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        athlete_combo = ttk.Combobox(main_frame, textvariable=athlete_var, 
                                values=list(athlete_dict.keys()), font=('Arial', 11))
        athlete_combo.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Соревнование
        tk.Label(main_frame, text="Соревнование*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        competition_combo = ttk.Combobox(main_frame, textvariable=competition_var, 
                                    values=list(competition_dict.keys()), font=('Arial', 11))
        competition_combo.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Упражнение
        tk.Label(main_frame, text="Упражнение*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        exercise_entry = tk.Entry(main_frame, textvariable=exercise_var, font=('Arial', 11), 
                                width=30, bg='white')
        exercise_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Результат
        tk.Label(main_frame, text="Результат*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        result_entry = tk.Entry(main_frame, textvariable=result_var, font=('Arial', 11), 
                            width=30, bg='white')
        result_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Дата
        tk.Label(main_frame, text="Дата*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        
        date_frame = tk.Frame(main_frame, bg='#ecf0f1')
        date_frame.grid(row=row, column=1, sticky='ew', pady=8)
        
        date_entry = tk.Entry(date_frame, textvariable=date_var, font=('Arial', 11), 
                            width=15, bg='white')
        date_entry.pack(side=tk.LEFT, ipady=5)
        
        tk.Label(date_frame, text="(ГГГГ-ММ-ДД)", font=('Arial', 9), 
                bg='#ecf0f1', fg='#7f8c8d').pack(side=tk.LEFT, padx=5)
        row += 1
        
        # Место
        tk.Label(main_frame, text="Место*", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1', fg='#2c3e50').grid(row=row, column=0, sticky='w', pady=8)
        place_entry = tk.Entry(main_frame, textvariable=place_var, font=('Arial', 11), 
                            width=30, bg='white')
        place_entry.grid(row=row, column=1, sticky='ew', pady=8, ipady=5)
        row += 1
        
        # Кнопки
        button_frame = tk.Frame(main_frame, bg='#ecf0f1')
        button_frame.grid(row=row, column=0, columnspan=2, pady=30)
        
        def save_result():
            """Сохранение данных результата"""
            try:
                # Получение данных из полей
                athlete_key = athlete_var.get().strip()
                competition_key = competition_var.get().strip()
                exercise = exercise_var.get().strip()
                result_val = result_var.get().strip()
                date = date_var.get().strip()
                place = place_var.get().strip()
                
                # Валидация обязательных полей
                if not all([athlete_key, competition_key, exercise, result_val, date, place]):
                    messagebox.showerror("Ошибка", "Пожалуйста, заполните все обязательные поля (*)")
                    return
                
                # Получаем ID спортсмена и соревнования
                athlete_id = athlete_dict.get(athlete_key)
                competition_id = competition_dict.get(competition_key)
                
                if not athlete_id or not competition_id:
                    messagebox.showerror("Ошибка", "Неверно выбран спортсмен или соревнование")
                    return
                
                # Проверка формата даты
                try:
                    datetime.strptime(date, '%Y-%m-%d')
                except ValueError:
                    messagebox.showerror("Ошибка", "Неверный формат даты. Используйте ГГГГ-ММ-ДД")
                    return
                
                # Проверка числовых полей
                try:
                    result_float = float(result_val)
                    place_int = int(place)
                except ValueError:
                    messagebox.showerror("Ошибка", "Результат должен быть числом, место - целым числом")
                    return
                
                if result_id:
                    # Обновление существующего результата
                    self.cursor.execute("""
                        UPDATE Результаты 
                        SET ID_Спортсмена=?, ID_Соревнования=?, Упражнение=?, Результат=?, ДатаРезультата=?, Место=?
                        WHERE id=?
                    """, (athlete_id, competition_id, exercise, result_float, date, place_int, result_id))
                    messagebox.showinfo("Успех", "Данные результата обновлены!")
                else:
                    # Добавление нового результата
                    self.cursor.execute("""
                        INSERT INTO Результаты (ID_Спортсмена, ID_Соревнования, Упражнение, Результат, ДатаРезультата, Место)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (athlete_id, competition_id, exercise, result_float, date, place_int))
                    messagebox.showinfo("Успех", "Результат добавлен!")
                
                self.conn.commit()
                form_window.destroy()
                self.show_results()  # Обновляем список
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Произошла ошибка: {str(e)}")
        
        def delete_result():
            """Удаление результата"""
            if result_id and messagebox.askyesno("Подтверждение", 
                "Вы уверены, что хотите удалить этот результат?\nЭто действие нельзя отменить."):
                
                try:
                    # Удаляем результат
                    self.cursor.execute("DELETE FROM Результаты WHERE id = ?", (result_id,))
                    self.conn.commit()
                    
                    messagebox.showinfo("Успех", "Результат удален!")
                    form_window.destroy()
                    self.show_results()  # Обновляем список
                    
                except Exception as e:
                    messagebox.showerror("Ошибка", f"Произошла ошибка при удалении: {str(e)}")
        
        # Кнопка сохранения
        save_btn = tk.Button(button_frame, text="Сохранить", 
                        bg='#176876', fg='white', font=('Arial', 12, 'bold'),
                        command=save_result, padx=20, pady=10)
        save_btn.pack(side=tk.LEFT, padx=10)
        
        # Кнопка отмены
        cancel_btn = tk.Button(button_frame, text="❌ Отмена", 
                            bg='#8BB4C7', fg='white', font=('Arial', 12, 'bold'),
                            command=form_window.destroy, padx=20, pady=10)
        cancel_btn.pack(side=tk.LEFT, padx=10)
        
        # Настройка веса колонок для растягивания
        main_frame.columnconfigure(1, weight=1)
        
        # Фокус на первое поле
        athlete_combo.focus_set()
        
        # Обработка нажатия Enter для сохранения
        def on_enter(event):
            save_result()
        
        form_window.bind('<Return>', on_enter)

    def delete_result(self, result_id):
        """Удаление результата через диалоговое окно"""
        if messagebox.askyesno("Подтверждение удаления", 
            "Вы уверены, что хотите удалить этот результат?\nЭто действие нельзя отменить."):
            
            try:
                # Получаем информацию о результате для сообщения
                self.cursor.execute("""
                    SELECT s.ФИО, c.Название, r.Упражнение 
                    FROM Результаты r
                    JOIN Спортсмены s ON r.ID_Спортсмена = s.id
                    JOIN Соревнования c ON r.ID_Соревнования = c.id
                    WHERE r.id = ?
                """, (result_id,))
                result_info = self.cursor.fetchone()
                
                # Удаляем результат
                self.cursor.execute("DELETE FROM Результаты WHERE id = ?", (result_id,))
                self.conn.commit()
                
                if result_info:
                    messagebox.showinfo("Успех", f"Результат '{result_info[0]} - {result_info[1]} - {result_info[2]}' удален!")
                else:
                    messagebox.showinfo("Успех", "Результат удален!")
                    
                self.show_results()  # Обновляем список
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Произошла ошибка при удалении: {str(e)}")
    
    #def add_news(self):
        #messagebox.showinfo("Информация", "Функция добавления новости")

def main():
    root = tk.Tk()
    app = SportsComplexApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()