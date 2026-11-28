"""
Этого бота мы делали в качестве финального проекта еще на втором курсе.
Я поняла, что мне он был бы очень полезен в формате интерфейса, поэтому решила перенести его.
Я много чего переделала и адаптировала, по сути от прошлого проекта осталась идея + база рецептов + реплики бота
Функцию рецепта по продуктам я тоже переделала.
В нашем проекте все продукты должны быть в списке ингредиентов, чтобы выдать рецепт.
Здесь другая система.

Важное: я нашла в документации красивый вид чата, но не нашла, как с ним работать.
С эттм помог ИИ.
Все моменты, которые объяснял он, я отметила (в основном это все с session_state).

На этом все. Спасибо!"""

from recipes import get_recipes

salads, soups, second_dishes, all_recepies = get_recipes()

import random # библиотека для генерации случайных чисел (понадобится для случайных рецептов)
import streamlit as st

st.set_page_config(page_title="Бот рецептов", page_icon="🍲")
st.title("🍲 Бот рецептов")
st.image('https://i.pinimg.com/236x/65/03/ac/6503ac8b960605e85fdd282a0fc703c7.jpg')

# С системой session_state помог разобраться ИИ
if "started" not in st.session_state:
    st.session_state.started = False
if "finished" not in st.session_state:
    st.session_state.finished = False
if "messages" not in st.session_state:
    st.session_state.messages = []

# Функция для красивого вывода рецептов
def recipe_to_text(recipe):
    name, ingredients, instructions = recipe
    ingredients_text = "\n".join(
        f"- **{ingredient}:** {amount}"
        for ingredient, amount in ingredients.items()
    )
    return (f"**{name}**\n\n"
        f"Понадобятся следующие ингредиенты:\n{ingredients_text}\n\n"
        f"Инструкция по приготовлению: \n{instructions}\n\n---------\n\n")


# Функция для поиска рецепта по введенным через запятую продуктам
# Функция очень слабая, но я не стала заморачиваться
# В этом случае принцип такой, что выдаются некоторые рецепты, в которых есть один или несколько указанных ингредиентов
def find_by_products(user_text):
    # Продукты вводятся через запятую
    products = [
        product.strip().casefold().replace("ё", "е")
        for product in user_text.split(",")
        if product.strip()
    ]
    if not products:
        return []

    matches = []
    for recipe in all_recepies:
        ingredient_names = [
            name.casefold().replace("ё", "е")
            for name in recipe[1].keys()
        ]
        matched = [
            product for product in products
            if any(product in name or name in product for name in ingredient_names)
        ]
        if matched:
            matches.append((len(matched), recipe))

    matches.sort(key=lambda item: item[0], reverse=True)
    return [recipe for _, recipe in matches[:3]]


# Для истории сообщений (тоже от ИИ)
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if not st.session_state.started:
    st.write('Привет! Я - Бот рецептов и сегодня мы будем дергать тебя за волосы...' 
        'Шутка. Кажется, кто-то хочет создать собственный ресторан и сам дёргать за волосы подчинённых.'
        'Если ты, юный Реми, хочешь удивить даже Антуана Эго, тебе надо запастись мотивацией.' 
        'Для начала давай повторим извествейшую цитату из мультфильма "Рататуй" - "Готовить может каждый"')
    # К сожалению, я не поняла, как починить проблему, что этот текст остается на экране, пока не будет введено "Готовить может каждый"
    # Много пыталась это почнить, но решиала все равно не откзываться от идеи

# строка записи меняет надпись в зависимости от сессии (активация бота через фразу или выполнение функций)
placeholder = ("Напиши: готовить может каждый!"
    if not st.session_state.started
    else 'Напиши название рецепта, введи продкуты через запятую или запроси случайный рецепт. Для завершения напиши "хватит"')

user_text = st.chat_input(
    placeholder,
    disabled=st.session_state.finished
)

if user_text:
    st.session_state.messages.append({"role": "user", "content": user_text}) # Красивый вид чата бота и человека (подсказал ИИ)

# Здесь требуем от пользователя написать "Готовить может каждый". Пока не напишет, session переходит дальше
    if not st.session_state.started:
        if user_text.casefold().strip(" !.,") == "готовить может каждый":
            st.session_state.started = True
            answer = ('Поздравляю с открытием своего ресторана! ' 
                      'Напиши продукты через запятую или запроси случайный рецепт. ' 
                      'Если нужен конкретный рецепт, напишите его название. '
                      'Если новое меню для ресторана, по твоему мнению, готово, напиши "хватит", и беги скорее на кухню радовать посетителей!')
        else:
            answer = (
                'Ныне почивший Огюст Густо говорил: «Готовить может каждый»'
                'Повтори наш лозунг, чтобы вступить в бой и доказать всем французским критикам свое величие!')

# Завершение работы с ботом
    elif user_text.casefold().strip() == "хватит":
        st.session_state.finished = True
        answer = ('Жаль с тобой расставаться, Реми, но я уверен, что твоя семья и твой верный Лингвини всегда тебе помогут. '
            'Я тебя научил всему, что знаю сам. До встречи в "Рататуе"...')

    else: # Если выполнены другие условия (кроме хватит и начала работы с ботом)
        query = user_text.casefold().strip()
        # Передаем случайные рецепты
        if "случайный салат" in query:
            recipe = random.choice(salads)
            answer = recipe_to_text(recipe)

        elif "случайный суп" in query:
            recipe = random.choice(soups)
            answer = recipe_to_text(recipe)

        elif "случайное второе блюдо" in query:
            recipe = random.choice(second_dishes)
            answer = recipe_to_text(recipe)

        elif "случайный рецепт" in query:
            recipe = random.choice(all_recepies)
            answer = recipe_to_text(recipe)

        elif query.startswith("как готовить "):
            recipe_name = query.removeprefix("как готовить ").strip()
            recipe = next((item for item in all_recepies
                if item[0].casefold() == recipe_name),
                None)
            if recipe:
                answer = recipe_to_text(recipe)
            else:
                answer = "Не нашёл такой рецепт. Проверь название."
        # если перечислены продукты через запятую
        # что создает проблему: если продукт один (запятой нет), то бот сломается
        # я не стала исправлять, извините
        elif "," in user_text:
            recipes = find_by_products(user_text)
            if recipes:
                answer = "Ох, а вот и нашелся интересный рецепт! Думаю, весь Париж будет без умолку говорить об этом блюде\n\n"
                answer += "\n".join(recipe_to_text(item) for item in recipes)
            else:
                answer = ("Не нашёл рецептов с этими продуктами."
                          "Попробуй ввести другие ингредиенты через запятую.")
                
        # когда пользователь пишет что-то другое
        else:
            answer = ("Похоже, Реми, вы опять поссорились с Лингвини. "
                "Померитесь уже наконец-то и потом приходите ко мне. Может быть. я даже помогу")
    # тоже от ИИ
    st.session_state.messages.append({"role": "assistant", "content": answer})
    st.rerun()
