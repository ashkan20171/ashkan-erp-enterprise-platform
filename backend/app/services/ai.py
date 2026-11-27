from backend.app.core.config import settings

class AIProvider:
    name = "local"
    async def ask(self, question: str) -> str:
        q = question.lower()
        if "موجودی" in question or "inventory" in q:
            return "پیشنهاد AI: کالاهای کم‌موجودی را اولویت‌بندی کنید و برای اقلام بحرانی درخواست خرید ایجاد کنید."
        if "فروش" in question or "sales" in q:
            return "پیشنهاد AI: روند فروش، نرخ تبدیل و مشتریان با افت خرید را بررسی و پیگیری‌های اولویت‌دار ایجاد کنید."
        if "مال" in question or "finance" in q:
            return "پیشنهاد AI: مطالبات سررسیدشده و نوسان هزینه‌ها را بررسی کنید؛ اقدام مالی حساس نیازمند تأیید مدیر است."
        return "این تحلیل در Provider محلی شبیه‌سازی شده است. برای تحلیل مدل زبانی واقعی، AI_PROVIDER را روی Provider سازمانی تنظیم کنید."

class OpenAIProvider(AIProvider):
    name = "openai"
    async def ask(self, question: str) -> str:
        if not settings.openai_api_key:
            return "کلید API برای Provider انتخاب‌شده تنظیم نشده است."
        return "OpenAI adapter آماده است؛ اتصال واقعی API را می‌توان در لایه Provider بدون تغییر UI فعال کرد."

def get_ai_provider() -> AIProvider:
    return OpenAIProvider() if settings.ai_provider.lower() == "openai" else AIProvider()
