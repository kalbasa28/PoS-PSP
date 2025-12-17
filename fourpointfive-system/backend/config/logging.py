from django.utils.log import AdminEmailHandler
from django.conf import settings

# Needed to get around Django restrictions in DEBUG mode
class ConditionalAdminEmailHandler(AdminEmailHandler):
    def emit(self, record):
        if not getattr(settings, "SEND_ADMIN_EMAILS", False):
            return
        super().emit(record)