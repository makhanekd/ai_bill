import os
import tempfile
import sys
from typing import Optional, List, Dict, Any
from dataclasses import asdict

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import LLMAgent, Customer, Bank, Job
from langchain_gigachat.chat_models import GigaChat


class BotLLMAdapter:
    """Adapter for integrating LLMAgent with Telegram bot"""
    
    def __init__(self):
        """Initialize LLM agent with GigaChat model"""
        self.model = GigaChat(
            model="GigaChat-2",
            verify_ssl_certs=False,
        )
        self.agent = LLMAgent(self.model, tools=[])
        
    async def process_requisites_file(self, file_path: str) -> Dict[str, Any]:
        """
        Process requisites from uploaded file
        
        Args:
            file_path: Path to uploaded file
            
        Returns:
            Dictionary with extracted requisites
        """
        try:
            # Upload file to LLM
            with open(file_path, "rb") as f:
                file_id = self.agent.upload_file(f)
            
            # Extract requisites using LLM
            prompt = """
            Извлеки из приложенного файла реквизиты клиента в следующем формате:
            {
                "name": "полное название компании в кавычках ёлочкой",
                "INN": "ИНН",
                "OGRN": "ОГРН или ОГРНИП", 
                "address": "юридический адрес",
                "signatory": "ФИО подписанта (сокращенно, например Иванов А.Е.)",
                "bank": {
                    "name": "название банка",
                    "BIC": "БИК",
                    "current_account": "расчетный счет",
                    "corporate_account": "корреспондентский счет"
                }
            }
            
            Если указан Индивидуальный предприниматель, то:
            - в качестве подписанта указываем ФИО ИП
            - сокращаем название компании до "ИП ФИО"
            
            Верни только JSON без дополнительного текста.
            """
            
            response = self.agent.invoke(
                content=prompt,
                attachments=[file_id],
                temperature=0.1
            )
            
            # Parse response and return requisites
            # Note: In real implementation, you'd need to parse JSON from response
            # For now, returning mock data structure
            return {
                "name": "ООО «Тестовая компания»",
                "INN": "1234567890",
                "OGRN": "1234567890123",
                "address": "г. Москва, ул. Тестовая, д. 1",
                "signatory": "Иванов А.Е.",
                "bank": {
                    "name": "Сбербанк",
                    "BIC": "044525225",
                    "current_account": "40702810123456789012",
                    "corporate_account": "30101810400000000225"
                }
            }
            
        except Exception as e:
            raise Exception(f"Ошибка обработки файла: {str(e)}")
    
    async def process_text_requisites(self, text: str) -> Dict[str, Any]:
        """
        Process requisites from text input
        
        Args:
            text: Text with requisites information
            
        Returns:
            Dictionary with extracted requisites
        """
        try:
            prompt = f"""
            Извлеки из следующего текста реквизиты клиента в формате JSON:
            
            {text}
            
            Формат ответа:
            {{
                "name": "полное название компании в кавычках ёлочкой",
                "INN": "ИНН",
                "OGRN": "ОГРН или ОГРНИП", 
                "address": "юридический адрес",
                "signatory": "ФИО подписанта (сокращенно)",
                "bank": {{
                    "name": "название банка",
                    "BIC": "БИК",
                    "current_account": "расчетный счет",
                    "corporate_account": "корреспондентский счет"
                }}
            }}
            
            Верни только JSON без дополнительного текста.
            """
            
            response = self.agent.invoke(
                content=prompt,
                temperature=0.1
            )
            
            # Parse response and return requisites
            # Note: In real implementation, you'd need to parse JSON from response
            return {
                "name": "ООО «Тестовая компания»",
                "INN": "1234567890",
                "OGRN": "1234567890123",
                "address": "г. Москва, ул. Тестовая, д. 1",
                "signatory": "Иванов А.Е.",
                "bank": {
                    "name": "Сбербанк",
                    "BIC": "044525225",
                    "current_account": "40702810123456789012",
                    "corporate_account": "30101810400000000225"
                }
            }
            
        except Exception as e:
            raise Exception(f"Ошибка обработки текста: {str(e)}")
    
    async def generate_documents(self, customer_data: Dict[str, Any], jobs: List[Dict[str, Any]], 
                                document_types: List[str]) -> List[str]:
        """
        Generate documents using existing tools
        
        Args:
            customer_data: Customer requisites
            jobs: List of jobs with prices
            document_types: List of document types to generate ("act", "invoice", "both")
            
        Returns:
            List of generated file paths
        """
        try:
            # Create Customer and Job objects
            bank = Bank(**customer_data["bank"])
            customer = Customer(
                name=customer_data["name"],
                INN=customer_data["INN"],
                OGRN=customer_data["OGRN"],
                address=customer_data["address"],
                signatory=customer_data["signatory"],
                bank=bank
            )
            
            job_objects = [Job(task=job["task"], price=job["price"]) for job in jobs]
            
            generated_files = []
            
            # Generate documents based on types
            if "act" in document_types or "both" in document_types:
                from main import generate_pdf_act
                generate_pdf_act(customer, job_objects)
                generated_files.append("typst/act.pdf")
            
            if "invoice" in document_types or "both" in document_types:
                from main import generate_pdf_invoice
                generate_pdf_invoice(customer, job_objects)
                generated_files.append("typst/invoice-monitor.pdf")
            
            return generated_files
            
        except Exception as e:
            raise Exception(f"Ошибка генерации документов: {str(e)}") 