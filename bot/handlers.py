import os
import json
import tempfile
from typing import Dict, Any, List

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from .states import DocumentGenerationStates
from .keyboards import (
    get_document_type_keyboard,
    get_requisites_input_keyboard,
    get_confirmation_keyboard,
    get_main_menu_keyboard,
    get_cancel_keyboard
)
from .llm_adapter import BotLLMAdapter
from .config import load_config

router = Router()
config = load_config()
llm_adapter = BotLLMAdapter()

# User data storage (in production, use proper database)
user_data: Dict[int, Dict[str, Any]] = {}


@router.message(Command("start"))
async def cmd_start(message: Message):
    """Handle /start command"""
    await message.answer(
        "👋 Добро пожаловать в бот для генерации документов!\n\n"
        "Я помогу вам создать акт выполненных работ или счёт.\n\n"
        "Нажмите кнопку ниже, чтобы начать:",
        reply_markup=get_main_menu_keyboard()
    )


@router.message(Command("help"))
async def cmd_help(message: Message):
    """Handle /help command"""
    help_text = """
📋 <b>Как использовать бота:</b>

1️⃣ <b>Выберите тип документа:</b>
   • Акт выполненных работ
   • Счёт
   • Оба документа

2️⃣ <b>Введите реквизиты клиента:</b>
   • Загрузите файл с реквизитами
   • Или введите информацию вручную

3️⃣ <b>Укажите выполненные работы:</b>
   • Название каждой работы
   • Стоимость за работу

4️⃣ <b>Подтвердите и получите документы</b>

📝 <b>Поддерживаемые форматы файлов:</b>
   • PDF, TXT, DOC, DOCX

❓ Если возникли вопросы, используйте /help
    """
    await message.answer(help_text, parse_mode="HTML")


@router.callback_query(F.data == "start_generation")
async def start_generation(callback: CallbackQuery, state: FSMContext):
    """Start document generation process"""
    await state.set_state(DocumentGenerationStates.choosing_document_type)
    await callback.message.edit_text(
        "📄 Выберите тип документа для генерации:",
        reply_markup=get_document_type_keyboard()
    )


@router.callback_query(F.data == "help")
async def show_help(callback: CallbackQuery):
    """Show help information"""
    help_text = """
📋 <b>Как использовать бота:</b>

1️⃣ <b>Выберите тип документа:</b>
   • Акт выполненных работ
   • Счёт
   • Оба документа

2️⃣ <b>Введите реквизиты клиента:</b>
   • Загрузите файл с реквизитами
   • Или введите информацию вручную

3️⃣ <b>Укажите выполненные работы:</b>
   • Название каждой работы
   • Стоимость за работу

4️⃣ <b>Подтвердите и получите документы</b>

📝 <b>Поддерживаемые форматы файлов:</b>
   • PDF, TXT, DOC, DOCX

❓ Если возникли вопросы, используйте /help
    """
    await callback.message.edit_text(help_text, parse_mode="HTML", reply_markup=get_main_menu_keyboard())


@router.callback_query(F.data.startswith("doc_type:"))
async def handle_document_type(callback: CallbackQuery, state: FSMContext):
    """Handle document type selection"""
    doc_type = callback.data.split(":")[1]
    
    # Store document type in user data
    user_id = callback.from_user.id
    if user_id not in user_data:
        user_data[user_id] = {}
    user_data[user_id]["document_type"] = doc_type
    
    await state.set_state(DocumentGenerationStates.input_requisites)
    await callback.message.edit_text(
        "📋 Теперь введите реквизиты клиента.\n\n"
        "Вы можете загрузить файл с реквизитами или ввести информацию вручную:",
        reply_markup=get_requisites_input_keyboard()
    )


@router.callback_query(F.data.startswith("req_input:"))
async def handle_requisites_input(callback: CallbackQuery, state: FSMContext):
    """Handle requisites input method selection"""
    input_method = callback.data.split(":")[1]
    
    user_id = callback.from_user.id
    if user_id not in user_data:
        user_data[user_id] = {}
    user_data[user_id]["req_input_method"] = input_method
    
    if input_method == "file":
        await callback.message.edit_text(
            "📎 Загрузите файл с реквизитами клиента.\n\n"
            "Поддерживаемые форматы: PDF, TXT, DOC, DOCX\n"
            "Максимальный размер: 10 МБ",
            reply_markup=get_cancel_keyboard()
        )
    else:  # text
        await callback.message.edit_text(
            "✏️ Введите реквизиты клиента в текстовом формате.\n\n"
            "Пример:\n"
            "ООО «Рога и копыта»\n"
            "ИНН: 1234567890\n"
            "ОГРН: 1234567890123\n"
            "Адрес: г. Москва, ул. Примерная, д. 1\n"
            "Подписант: Иванов Иван Иванович\n"
            "Банк: Сбербанк\n"
            "БИК: 044525225\n"
            "Р/с: 40702810123456789012\n"
            "К/с: 30101810400000000225",
            reply_markup=get_cancel_keyboard()
        )


@router.callback_query(F.data.startswith("back:"))
async def handle_back(callback: CallbackQuery, state: FSMContext):
    """Handle back button"""
    back_to = callback.data.split(":")[1]
    
    if back_to == "document_type":
        await state.set_state(DocumentGenerationStates.choosing_document_type)
        await callback.message.edit_text(
            "📄 Выберите тип документа для генерации:",
            reply_markup=get_document_type_keyboard()
        )


@router.message(StateFilter(DocumentGenerationStates.input_requisites), F.document)
async def handle_document_upload(message: Message, state: FSMContext):
    """Handle document upload for requisites"""
    user_id = message.from_user.id
    
    # Check file size
    if message.document.file_size > config.bot.max_file_size:
        await message.answer(
            f"❌ Файл слишком большой. Максимальный размер: {config.bot.max_file_size // (1024*1024)} МБ",
            reply_markup=get_cancel_keyboard()
        )
        return
    
    # Check file type
    file_ext = os.path.splitext(message.document.file_name)[1].lower()
    if file_ext not in config.bot.allowed_file_types:
        await message.answer(
            f"❌ Неподдерживаемый формат файла. Разрешены: {', '.join(config.bot.allowed_file_types)}",
            reply_markup=get_cancel_keyboard()
        )
        return
    
    try:
        # Download file
        file_path = f"temp/{message.document.file_id}_{message.document.file_name}"
        os.makedirs("temp", exist_ok=True)
        
        await message.bot.download(message.document, file_path)
        
        # Process file with LLM
        await message.answer("🔄 Обрабатываю файл с реквизитами...")
        requisites = await llm_adapter.process_requisites_file(file_path)
        
        # Store requisites
        user_data[user_id]["requisites"] = requisites
        
        # Clean up
        os.remove(file_path)
        
        await state.set_state(DocumentGenerationStates.input_tasks)
        await message.answer(
            "✅ Реквизиты обработаны!\n\n"
            "Теперь введите выполненные работы.\n\n"
            "Формат: <b>название работы - стоимость</b>\n"
            "Пример:\n"
            "• Разработка сайта - 50000\n"
            "• Дизайн логотипа - 15000\n"
            "• Настройка сервера - 25000\n\n"
            "Введите каждую работу с новой строки:",
            parse_mode="HTML",
            reply_markup=get_cancel_keyboard()
        )
        
    except Exception as e:
        await message.answer(
            f"❌ Ошибка обработки файла: {str(e)}",
            reply_markup=get_cancel_keyboard()
        )


@router.message(StateFilter(DocumentGenerationStates.input_requisites), F.text)
async def handle_text_requisites(message: Message, state: FSMContext):
    """Handle text input for requisites"""
    user_id = message.from_user.id
    
    if message.text == "❌ Отменить":
        await state.clear()
        await message.answer(
            "❌ Операция отменена.",
            reply_markup=get_main_menu_keyboard()
        )
        return
    
    try:
        # Process text with LLM
        await message.answer("🔄 Обрабатываю реквизиты...")
        requisites = await llm_adapter.process_text_requisites(message.text)
        
        # Store requisites
        user_data[user_id]["requisites"] = requisites
        
        await state.set_state(DocumentGenerationStates.input_tasks)
        await message.answer(
            "✅ Реквизиты обработаны!\n\n"
            "Теперь введите выполненные работы.\n\n"
            "Формат: <b>название работы - стоимость</b>\n"
            "Пример:\n"
            "• Разработка сайта - 50000\n"
            "• Дизайн логотипа - 15000\n"
            "• Настройка сервера - 25000\n\n"
            "Введите каждую работу с новой строки:",
            parse_mode="HTML",
            reply_markup=get_cancel_keyboard()
        )
        
    except Exception as e:
        await message.answer(
            f"❌ Ошибка обработки реквизитов: {str(e)}",
            reply_markup=get_cancel_keyboard()
        )


@router.message(StateFilter(DocumentGenerationStates.input_tasks), F.text)
async def handle_tasks_input(message: Message, state: FSMContext):
    """Handle tasks and prices input"""
    user_id = message.from_user.id
    
    if message.text == "❌ Отменить":
        await state.clear()
        await message.answer(
            "❌ Операция отменена.",
            reply_markup=get_main_menu_keyboard()
        )
        return
    
    try:
        # Parse tasks from text
        lines = message.text.strip().split('\n')
        jobs = []
        
        for line in lines:
            if ' - ' in line:
                task, price_str = line.split(' - ', 1)
                try:
                    price = int(price_str.strip())
                    jobs.append({"task": task.strip(), "price": price})
                except ValueError:
                    await message.answer(
                        f"❌ Неверный формат цены в строке: {line}\n"
                        "Цена должна быть числом.",
                        reply_markup=get_cancel_keyboard()
                    )
                    return
        
        if not jobs:
            await message.answer(
                "❌ Не найдено ни одной работы.\n"
                "Используйте формат: название работы - стоимость",
                reply_markup=get_cancel_keyboard()
            )
            return
        
        # Store jobs
        user_data[user_id]["jobs"] = jobs
        
        # Show summary
        requisites = user_data[user_id]["requisites"]
        doc_type = user_data[user_id]["document_type"]
        
        summary = f"""
📋 <b>Сводка по документу:</b>

<b>Тип документа:</b> {doc_type}
<b>Клиент:</b> {requisites['name']}
<b>ИНН:</b> {requisites['INN']}
<b>Подписант:</b> {requisites['signatory']}

<b>Выполненные работы:</b>
"""
        total = 0
        for job in jobs:
            summary += f"• {job['task']} - {job['price']} ₽\n"
            total += job['price']
        
        summary += f"\n<b>Итого:</b> {total} ₽\n\n"
        summary += "Всё верно? Подтвердите генерацию:"
        
        await state.set_state(DocumentGenerationStates.confirmation)
        await message.answer(
            summary,
            parse_mode="HTML",
            reply_markup=get_confirmation_keyboard()
        )
        
    except Exception as e:
        await message.answer(
            f"❌ Ошибка обработки работ: {str(e)}",
            reply_markup=get_cancel_keyboard()
        )


@router.callback_query(F.data.startswith("confirm:"))
async def handle_confirmation(callback: CallbackQuery, state: FSMContext):
    """Handle confirmation of document generation"""
    user_id = callback.from_user.id
    confirm = callback.data.split(":")[1]
    
    if confirm == "no":
        await state.clear()
        await callback.message.edit_text(
            "❌ Генерация отменена.",
            reply_markup=get_main_menu_keyboard()
        )
        return
    
    # Start generation
    await state.set_state(DocumentGenerationStates.processing)
    await callback.message.edit_text("🔄 Генерирую документы...")
    
    try:
        # Get data
        requisites = user_data[user_id]["requisites"]
        jobs = user_data[user_id]["jobs"]
        doc_type = user_data[user_id]["document_type"]
        
        # Determine document types to generate
        if doc_type == "both":
            document_types = ["act", "invoice"]
        else:
            document_types = [doc_type]
        
        # Generate documents
        generated_files = await llm_adapter.generate_documents(
            requisites, jobs, document_types
        )
        
        # Send generated files
        for file_path in generated_files:
            if os.path.exists(file_path):
                file = FSInputFile(file_path)
                await callback.message.answer_document(file)
            else:
                await callback.message.answer(f"❌ Ошибка: файл {file_path} не найден")
        
        await callback.message.answer(
            "✅ Документы успешно сгенерированы!",
            reply_markup=get_main_menu_keyboard()
        )
        
        # Clear state and user data
        await state.clear()
        if user_id in user_data:
            del user_data[user_id]
        
    except Exception as e:
        await callback.message.edit_text(
            f"❌ Ошибка генерации документов: {str(e)}",
            reply_markup=get_main_menu_keyboard()
        )
        await state.clear()


@router.message(StateFilter(None))
async def handle_unknown_message(message: Message):
    """Handle unknown messages"""
    await message.answer(
        "🤔 Не понимаю эту команду.\n\n"
        "Используйте /start для начала работы или /help для справки.",
        reply_markup=get_main_menu_keyboard()
    ) 