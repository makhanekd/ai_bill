from aiogram.fsm.state import State, StatesGroup

class DocumentGenerationStates(StatesGroup):
    """States for document generation flow"""
    
    # Initial state - choosing document type
    choosing_document_type = State()
    
    # Input requisites (file or text)
    input_requisites = State()
    
    # Input tasks and prices
    input_tasks = State()
    
    # Confirmation before generation
    confirmation = State()
    
    # Processing state (generating documents)
    processing = State() 