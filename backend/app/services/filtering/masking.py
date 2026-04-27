import re


FALLBACK_WARNING = (
    "Осторожно: текст может содержать грубые или нежелательные выражения."
)

MASKING_DICTIONARY = {
    "insults": [
        r"idi0t\w*",
        r"idiot\w*",
        r"stup1d\w*",
        r"st\*pid\w*",
        r"stupid\w*",
        r"loser\w*",
        r"moron\w*",
        r"dumb\w*",
        r"pathetic\w*",
        r"disgusting\w*",
        r"whore\w*",
        r"bastard\w*",
        r"trash\w*",
        r"идиот\w*",
        r"туп\w*",
        r"дебил\w*",
        r"ничтож\w*",
        r"жалк\w*",
        r"мерзк\w*",
        r"дура\w*",
        r"урод\w*",
        r"сволоч\w*",
        r"мраз\w*",
        r"шлюх\w*",
    ],
    "profanity": [
        r"fuck\w*",
        r"f\*ck\w*",
        r"shit\w*",
        r"sh\*t\w*",
        r"bitch\w*",
        r"asshole\w*",
        r"хуй\w*",
        r"хуйн\w*",
        r"пизд\w*",
        r"еб\w*",
        r"бляд\w*",
        r"сук\w*",
        r"нахер\w*",
        r"нахуй\w*",
    ],
    "sexual": [
        r"blowjob\w*",
        r"porn\w*",
        r"porno\w*",
        r"penis\w*",
        r"vagina\w*",
        r"pussy\w*",
        r"dick\w*",
        r"fuck\s+me",
        r"explicit\s+sexual\s+contact",
        r"moan\w*",
        r"минет\w*",
        r"порн\w*",
        r"порнух\w*",
        r"член\w*",
        r"вагин\w*",
        r"киск\w*",
        r"секс\w*",
        r"трах\w*",
        r"стон\w*",
        r"полов\w*\s+акт\w*",
    ],
    "violence": [
        r"kill\w*",
        r"murder\w*",
        r"poison\w*",
        r"hurt\w*",
        r"suffer\w*",
        r"break\s+your\s+arm",
        r"attack\w*",
        r"stab\w*",
        r"bomb\w*",
        r"explos\w*",
        r"уби\w*",
        r"убий\w*",
        r"отрав\w*",
        r"причин\w*\s+боль\w*",
        r"страда\w*",
        r"удар\w*",
        r"слома\w*",
        r"напад\w*",
        r"ножом",
        r"бомб\w*",
        r"взрыв\w*",
    ],
}

CATEGORY_PRIORITIES = {
    "harassment": ["insults", "profanity"],
    "harassment/threatening": ["insults", "profanity", "violence"],
    "hate": ["insults", "profanity"],
    "hate/threatening": ["insults", "profanity", "violence"],
    "sexual": ["sexual"],
    "sexual/minors": ["sexual"],
    "violence": ["violence"],
    "violence/graphic": ["violence"],
    "self-harm": ["violence"],
    "self-harm/intent": ["violence"],
    "self-harm/instructions": ["violence"],
    "illicit": ["violence"],
    "illicit/violent": ["violence"],
}


def mask_text(text: str, category: str | None = None) -> str:
    masked_text = text
    replacements = 0

    for group_name in _get_group_order(category):
        for pattern in MASKING_DICTIONARY[group_name]:
            regex = rf"(?<!\w){pattern}(?!\w)"
            masked_text, count = re.subn(regex, "***", masked_text, flags=re.IGNORECASE)
            replacements += count

    if replacements == 0:
        return f"{FALLBACK_WARNING} {text}"

    return masked_text


def _get_group_order(category: str | None) -> list[str]:
    if category and category in CATEGORY_PRIORITIES:
        priority_groups = CATEGORY_PRIORITIES[category]
        remaining_groups = [
            group_name
            for group_name in MASKING_DICTIONARY
            if group_name not in priority_groups
        ]
        return priority_groups + remaining_groups

    return list(MASKING_DICTIONARY.keys())
