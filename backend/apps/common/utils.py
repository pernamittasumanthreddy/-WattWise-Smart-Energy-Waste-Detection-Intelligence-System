from django.core.exceptions import ValidationError


def get_client_ip(request):
    if not request:
        return None
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    if xff:
        return xff.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


def log_audit(
    user,
    action,
    entity_type="",
    entity_id="",
    details=None,
    organization=None,
    request=None,
):
    from apps.audit.models import AuditLog

    try:
        org = organization
        if org is None and user is not None and getattr(user, "primary_organization_id", None):
            org = user.primary_organization
        AuditLog.objects.create(
            user=user if user and getattr(user, "is_authenticated", False) else None,
            organization=org,
            action=action,
            entity_type=entity_type,
            entity_id=str(entity_id) if entity_id is not None else "",
            details=details or {},
            ip_address=get_client_ip(request),
        )
    except Exception:
        pass


def notify_users(users, title, message, category="system", severity="info", link="", organization=None):
    from apps.notifications.models import Notification

    objs = []
    for u in users:
        if u and getattr(u, "is_active", True):
            objs.append(
                Notification(
                    user=u,
                    organization=organization or getattr(u, "primary_organization", None),
                    title=title,
                    message=message,
                    category=category,
                    severity=severity,
                    link=link,
                )
            )
    if objs:
        Notification.objects.bulk_create(objs)


def validate_upload_extension(filename, allowed=(".csv", ".xlsx", ".xls")):
    lower = (filename or "").lower()
    if not any(lower.endswith(ext) for ext in allowed):
        raise ValidationError(f"Unsupported file type. Allowed extensions: {', '.join(allowed)}")
