from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

def get_document_type_keyboard() -> InlineKeyboardMarkup:
    """Keyboard for choosing document type"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="📄 Акт", callback_data="doc_type:act"))
    builder.add(InlineKeyboardButton(text="💰 Счёт", callback_data="doc_type:invoice"))
    builder.add(InlineKeyboardButton(text="📋 Акт и Счёт", callback_data="doc_type:both"))
    builder.adjust(1)
    return builder.as_markup()

def get_requisites_input_keyboard() -> InlineKeyboardMarkup:
    """Keyboard for choosing requisites input method"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="📎 Загрузить файл", callback_data="req_input:file"))
    builder.add(InlineKeyboardButton(text="✏️ Ввести вручную", callback_data="req_input:text"))
    builder.add(InlineKeyboardButton(text="🔙 Назад", callback_data="back:document_type"))
    builder.adjust(1)
    return builder.as_markup()

def get_confirmation_keyboard() -> InlineKeyboardMarkup:
    """Keyboard for confirming document generation"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="✅ Подтвердить", callback_data="confirm:yes"))
    builder.add(InlineKeyboardButton(text="❌ Отменить", callback_data="confirm:no"))
    builder.adjust(2)
    return builder.as_markup()

def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    """Main menu keyboard"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="🆕 Создать документ", callback_data="start_generation"))
    builder.add(InlineKeyboardButton(text="ℹ️ Помощь", callback_data="help"))
    builder.adjust(1)
    return builder.as_markup()

def get_cancel_keyboard() -> ReplyKeyboardMarkup:
    """Simple cancel keyboard"""
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="❌ Отменить")]],
        resize_keyboard=True,
        one_time_keyboard=True
    ) 