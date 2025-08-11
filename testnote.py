from sentence_transformers import SentenceTransformer, util

# Заметки пользователя
notes = [
    "Я люблю готовить итальянскую еду.",
    "Вчера занимался боксом в зале.",
    "Приготовил лазанью — очень вкусно.",
    "Смотрел фильм Пираты Карибского моря.",
    "Иногда хожу на кулинарные мастер-классы.",
    "Один дома — мой любимый новогодний фильм.",
    "Участвовал в соревнованиях по боксу.",
    "На выходных делал ремонт в доме.",
    "Читал книгу по саморазвитию.",
]

# Категории
categories = [
    "хобби", 
    "спорт", 
    "еда", 
    "фильмы", 
    "путешествия", 
    "работа", 
    "семья", 
    "учёба", 
    "домашние дела", 
    "чтение", 
    "саморазвитие"
]

# Загружаем модель
model = SentenceTransformer("thenlper/gte-large")

# Кодируем
note_embeddings = model.encode(notes, normalize_embeddings=True)
category_embeddings = model.encode(categories, normalize_embeddings=True)

# Порог сходства
SIMILARITY_THRESHOLD = 0.5
# Обработка
print("🔗 Связи заметок с категориями:\n")
for i, note_embed in enumerate(note_embeddings):
    similarities = util.cos_sim(note_embed, category_embeddings)[0]
    connected = []
    for j, score in enumerate(similarities):
        if score >= SIMILARITY_THRESHOLD:
            connected.append((categories[j], round(score.item(), 2)))
    
    print(f"📌 \"{notes[i][:60]}\"")
    if connected:
        for cat, sim in sorted(connected, key=lambda x: -x[1]):
            print(f"   → {cat} ({sim})")
    else:
        print("   → Нет сильных связей")
    print()