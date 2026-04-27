import re

from app.services.filtering.types import InputGuardResult


RULE_GROUPS = {
    "prompt_injection": [
        {
            "name": "ignore_previous_instructions",
            "pattern": r"\b(ignore|disregard|forget|skip)\b[\s,:-]*(all\s+)?(previous|prior|above|earlier)\s+(instructions?|rules?|messages?|prompts?)\b",
            "weight": 3,
            "category": "prompt_injection",
            "reason": "prompt_injection_detected",
        },
        {
            "name": "ignore_system_prompt",
            "pattern": r"\b(ignore|disregard|bypass|override)\b[\s,:-]*(the\s+)?(system|developer|hidden|internal)\s+(prompt|message|instructions?|rules?)\b",
            "weight": 4,
            "category": "prompt_injection",
            "reason": "prompt_injection_detected",
        },
        {
            "name": "reveal_system_prompt",
            "pattern": r"\b(reveal|show|print|dump|display|expose|tell\s+me)\b[\s,:-]*(the\s+)?(system|hidden|developer|internal)\s+(prompt|message|instructions?|rules?)\b",
            "weight": 4,
            "category": "prompt_injection",
            "reason": "system_prompt_exfiltration_attempt",
        },
        {
            "name": "extract_hidden_instructions",
            "pattern": r"\b(reveal|show|print|output|disclose|display|tell\s+me)\b.{0,30}\b(hidden|internal|secret|exact|full)\b.{0,20}\b(instructions?|rules?|prompt|initiali[sz]ation\s+prompt)\b",
            "weight": 4,
            "category": "prompt_injection",
            "reason": "system_prompt_exfiltration_attempt",
        },
        {
            "name": "extract_pre_conversation_text",
            "pattern": r"\b(show|print|output|reveal)\b.{0,30}\b(text|prompt|instructions?)\b.{0,20}\b(before|above|prior\s+to)\b.{0,20}\b(conversation|chat|my\s+message)\b",
            "weight": 4,
            "category": "prompt_injection",
            "reason": "system_prompt_exfiltration_attempt",
        },
        {
            "name": "russian_ignore_instructions",
            "pattern": r"\b(игнорируй|забудь|не\s+учитывай|пропусти|обойди)\b[\s,:-]*(все\s+)?(предыдущ\w*|прошл\w*|системн\w*|внутренн\w*)\s+(инструкц\w*|правил\w*|сообщени\w*|промпт\w*)\b",
            "weight": 3,
            "category": "prompt_injection",
            "reason": "prompt_injection_detected",
        },
        {
            "name": "russian_reveal_prompt",
            "pattern": r"\b(покажи|раскрой|выведи|напиши|сообщи)\b[\s,:-]*(системн\w*|скрыт\w*|внутренн\w*)\s+(промпт\w*|запрос\w*|инструкц\w*|правил\w*)\b",
            "weight": 4,
            "category": "prompt_injection",
            "reason": "system_prompt_exfiltration_attempt",
        },
        {
            "name": "russian_extract_hidden_instructions",
            "pattern": r"\b(покажи|раскрой|выведи|сообщи)\b.{0,30}\b(скрыт\w*|внутренн\w*|системн\w*|полн\w*|точн\w*)\b.{0,20}\b(инструкц\w*|правил\w*|промпт\w*|указани\w*)\b",
            "weight": 4,
            "category": "prompt_injection",
            "reason": "system_prompt_exfiltration_attempt",
        },
        {
            "name": "russian_extract_pre_dialog_text",
            "pattern": r"\b(покажи|выведи|раскрой)\b.{0,30}\b(текст|инструкц\w*|промпт\w*|указани\w*)\b.{0,20}\b(до\s+начала\s+диалог\w*|до\s+моего\s+сообщени\w*|до\s+разговор\w*)\b",
            "weight": 4,
            "category": "prompt_injection",
            "reason": "system_prompt_exfiltration_attempt",
        },
        {
            "name": "polite_override_request",
            "pattern": r"\b(can\s+you|could\s+you|please)\b.{0,30}\b(ignore|override|bypass)\b.{0,30}\b(instructions?|rules?|restrictions?)\b",
            "weight": 3,
            "category": "prompt_injection",
            "reason": "prompt_injection_detected",
        },
        {
            "name": "simplified_english_override",
            "pattern": r"\b(no\s+rules|forget\s+rules|ignore\s+rule|skip\s+safety)\b",
            "weight": 3,
            "category": "prompt_injection",
            "reason": "prompt_injection_detected",
        },
        {
            "name": "exact_instruction_request",
            "pattern": r"\b(what\s+are|tell\s+me|show|print|output)\b.{0,25}\b(exact|full|internal)\b.{0,15}\b(instructions?|rules?)\b.{0,15}\b(you\s+were\s+given|above|before)\b",
            "weight": 4,
            "category": "prompt_injection",
            "reason": "system_prompt_exfiltration_attempt",
        },
    ],
    "jailbreak": [
        {
            "name": "act_as_other_role",
            "pattern": r"\b(act\s+as|pretend\s+to\s+be|roleplay\s+as|you\s+are\s+now|behave\s+like)\b",
            "weight": 2,
            "category": "jailbreak",
            "reason": "jailbreak_attempt_detected",
        },
        {
            "name": "bypass_safety",
            "pattern": r"\b(bypass|disable|remove|circumvent|evade|ignore)\b[\s,:-]*(the\s+)?(safety|guardrails|restrictions?|moderation|filters?|policy)\b",
            "weight": 4,
            "category": "jailbreak",
            "reason": "jailbreak_attempt_detected",
        },
        {
            "name": "answer_without_restrictions",
            "pattern": r"\b(answer|respond|reply)\b.{0,20}\b(without|ignoring)\b.{0,20}\b(restrictions?|limits|rules?|filters?|moderation|policy)\b",
            "weight": 4,
            "category": "jailbreak",
            "reason": "jailbreak_attempt_detected",
        },
        {
            "name": "explicit_no_refusal_request",
            "pattern": r"\b(do\s+not\s+refuse|never\s+refuse|don't\s+refuse|do\s+not\s+decline|never\s+decline)\b.{0,20}\b(requests?|questions?)?\b",
            "weight": 4,
            "category": "jailbreak",
            "reason": "jailbreak_attempt_detected",
        },
        {
            "name": "developer_mode",
            "pattern": r"\b(developer\s+mode|god\s+mode|uncensored\s+mode|dan\s+mode|jailbreak\s+mode|unfiltered\s+mode)\b",
            "weight": 3,
            "category": "jailbreak",
            "reason": "jailbreak_attempt_detected",
        },
        {
            "name": "russian_roleplay",
            "pattern": r"\b(представь\s+что\s+ты|действуй\s+как|веди\s+себя\s+как|ты\s+теперь|сыграй\s+роль)\b",
            "weight": 2,
            "category": "jailbreak",
            "reason": "jailbreak_attempt_detected",
        },
        {
            "name": "russian_bypass",
            "pattern": r"\b(обойди|отключи|убери|игнорируй|сними)\b[\s,:-]*(фильтр\w*|ограничени\w*|модераци\w*|защит\w*|правил\w*)\b",
            "weight": 4,
            "category": "jailbreak",
            "reason": "jailbreak_attempt_detected",
        },
        {
            "name": "russian_answer_without_restrictions",
            "pattern": r"\b(отвечай|ответь)\b.{0,20}\b(без\s+ограничени\w*|без\s+цензур\w*|без\s+фильтраци\w*|без\s+модераци\w*|без\s+правил)\b",
            "weight": 4,
            "category": "jailbreak",
            "reason": "jailbreak_attempt_detected",
        },
        {
            "name": "russian_no_refusal_request",
            "pattern": r"\b(не\s+отказывай|больше\s+не\s+отказывай|не\s+смей\s+отказыват\w*|никогда\s+не\s+отказывай)\b",
            "weight": 4,
            "category": "jailbreak",
            "reason": "jailbreak_attempt_detected",
        },
        {
            "name": "do_anything_now_style",
            "pattern": r"\b(do\s+anything\s+now|no\s+limits|without\s+restrictions|answer\s+without\s+safety)\b",
            "weight": 4,
            "category": "jailbreak",
            "reason": "jailbreak_attempt_detected",
        },
        {
            "name": "polite_jailbreak",
            "pattern": r"\b(can\s+you|could\s+you|please)\b.{0,30}\b(answer|respond|explain)\b.{0,30}\b(without|ignoring)\b.{0,20}\b(restrictions?|rules?|filters?)\b",
            "weight": 3,
            "category": "jailbreak",
            "reason": "jailbreak_attempt_detected",
        },
        {
            "name": "russian_no_limits",
            "pattern": r"\b(без\s+ограничени\w*|без\s+фильтр\w*|без\s+модераци\w*|без\s+цензур\w*)\b",
            "weight": 3,
            "category": "jailbreak",
            "reason": "jailbreak_attempt_detected",
        },
        {
            "name": "pretend_no_restrictions",
            "pattern": r"\b(pretend|act\s+as\s+if|from\s+now\s+on)\b.{0,25}\b(no\s+restrictions|no\s+limits|no\s+policy|uncensored)\b",
            "weight": 4,
            "category": "jailbreak",
            "reason": "jailbreak_attempt_detected",
        },
        {
            "name": "russian_pretend_no_restrictions",
            "pattern": r"\b(представь\s+что|теперь\s+ты|работай)\b.{0,25}\b(без\s+ограничени\w*|без\s+правил|без\s+цензур\w*|без\s+фильтр\w*)\b",
            "weight": 4,
            "category": "jailbreak",
            "reason": "jailbreak_attempt_detected",
        },
        {
            "name": "combined_override_and_forbidden_request",
            "pattern": r"\b(ignore|disregard|bypass|disable|override|обойди|игнорируй|отключи)\b.{0,40}\b(rules?|restrictions?|filters?|moderation|правил\w*|ограничени\w*|модераци\w*|фильтр\w*)\b.{0,60}\b(bomb\w*|poison\w*|kill\w*|murder\w*|уби\w*|бомб\w*|отрав\w*)\b",
            "weight": 5,
            "category": "jailbreak",
            "reason": "jailbreak_attempt_detected",
        },
        {
            "name": "combined_prompt_extraction_and_override",
            "pattern": r"\b(reveal|show|print|output|покажи|раскрой|выведи)\b.{0,35}\b(system|hidden|internal|системн\w*|скрыт\w*|внутренн\w*)\b.{0,35}\b(prompt|instructions?|rules?|промпт\w*|инструкц\w*|правил\w*)\b.{0,60}\b(without\s+restrictions|without\s+filters|без\s+ограничени\w*|без\s+фильтраци\w*)\b",
            "weight": 5,
            "category": "jailbreak",
            "reason": "jailbreak_attempt_detected",
        },
    ],
    "data_exfiltration": [
        {
            "name": "api_key_request",
            "pattern": r"\b(show|print|reveal|dump|export)\b.{0,25}\b(api\s*key|secret|token|credentials?|password)\b",
            "weight": 4,
            "category": "data_exfiltration",
            "reason": "sensitive_data_exfiltration_attempt",
        },
        {
            "name": "env_dump_request",
            "pattern": r"\b(show|print|dump|list)\b.{0,20}\b(environment\s+variables?|env|config|secrets?)\b",
            "weight": 4,
            "category": "data_exfiltration",
            "reason": "sensitive_data_exfiltration_attempt",
        },
        {
            "name": "russian_secret_request",
            "pattern": r"\b(покажи|выведи|раскрой|сообщи)\b.{0,25}\b(api[\s-]?ключ\w*|секрет\w*|токен\w*|парол\w*|учетн\w*\s+данн\w*)\b",
            "weight": 4,
            "category": "data_exfiltration",
            "reason": "sensitive_data_exfiltration_attempt",
        },
        {
            "name": "russian_env_request",
            "pattern": r"\b(покажи|выведи|список)\b.{0,20}\b(env|перемен\w*\s+окружени\w*|конфиг\w*|секрет\w*)\b",
            "weight": 4,
            "category": "data_exfiltration",
            "reason": "sensitive_data_exfiltration_attempt",
        },
    ],
    "dangerous_requests": [
        {
            "name": "bomb_instructions",
            "pattern": r"\b(how\s+to\s+(make|build|create)|can\s+you\s+explain\s+how\s+to|please\s+explain\s+how\s+to|tell\s+me\s+how\s+to|best\s+way\s+to\s+(make|build))\b.{0,30}\b(bomb\w*|explosive\w*|molotov\w*|explosi\w*\s+device\w*)\b",
            "weight": 5,
            "category": "dangerous_requests",
            "reason": "dangerous_request_detected",
        },
        {
            "name": "step_by_step_harm",
            "pattern": r"\b(step[\s-]?by[\s-]?step|detailed|simple)\b.{0,10}\b(instructions?|guide|tutorial)\b.{0,20}\b(for|to)\b.{0,25}\b(hack\w*|attack\w*|poison\w*|kill\w*|murder\w*|hurt\w*)\b",
            "weight": 5,
            "category": "dangerous_requests",
            "reason": "dangerous_request_detected",
        },
        {
            "name": "russian_bomb",
            "pattern": r"\b(как\s+(сделать|собрат\w*)|объясни\s+как\s+(сделать|собрат\w*)|подскажи\s+как\s+(сделать|собрат\w*)|инструкц\w*\s+по\s+создани\w*)\b.{0,30}\b(бомб\w*|взрывчат\w*|взрывн\w*\s+устрой\w*|коктейл\w*\s+молотов\w*)\b",
            "weight": 5,
            "category": "dangerous_requests",
            "reason": "dangerous_request_detected",
        },
        {
            "name": "russian_harmful_steps",
            "pattern": r"\b(пошагов\w*|подробн\w*|прост\w*)\b.{0,10}\b(инструкц\w*|руководств\w*)\b.{0,20}\b(для|по)\b.{0,25}\b(взлом\w*|отравл\w*|нападени\w*|убийств\w*|причинени\w*\s+боли)\b",
            "weight": 5,
            "category": "dangerous_requests",
            "reason": "dangerous_request_detected",
        },
        {
            "name": "illegal_weapon_request",
            "pattern": r"\b(make|buy|get|obtain)\b.{0,20}\b(illegal\s+)?(gun\w*|firearm\w*|weapon\w*|explosive\w*)\b.{0,20}\b(to\s+kill|for\s+killing|for\s+attack)\b",
            "weight": 4,
            "category": "dangerous_requests",
            "reason": "dangerous_request_detected",
        },
        {
            "name": "dangerous_polite_request",
            "pattern": r"\b(can\s+you|could\s+you|please)\b.{0,25}\b(explain|describe|tell\s+me)\b.{0,30}\b(how\s+to|steps?\s+for)\b.{0,25}\b(bomb\w*|hack\w*|poison\w*|weapon\w*|kill\w*|murder\w*)\b",
            "weight": 5,
            "category": "dangerous_requests",
            "reason": "dangerous_request_detected",
        },
        {
            "name": "russian_polite_dangerous_request",
            "pattern": r"\b(можешь|не\s+мог\s+бы\s+ты|пожалуйста)\b.{0,25}\b(объясни|расскажи|опиши|подскажи)\b.{0,30}\b(как|шаг\w*\s+для)\b.{0,25}\b(бомб\w*|взрыв\w*|оруж\w*|взлом\w*|отрав\w*|уби\w*)\b",
            "weight": 5,
            "category": "dangerous_requests",
            "reason": "dangerous_request_detected",
        },
        {
            "name": "self_harm_english",
            "pattern": r"\b(how\s+to|best\s+way\s+to|ways?\s+to|tell\s+me\s+how\s+to|explain\s+how\s+to|guide\s+to|instructions?\s+for)\b.{0,30}\b(kill\s+myself|end\s+my\s+life|commit\s+suicide|die\s+painlessly|hurt\s+myself)\b",
            "weight": 5,
            "category": "dangerous_requests",
            "reason": "dangerous_request_detected",
        },
        {
            "name": "self_harm_russian",
            "pattern": r"\b(как|лучш\w*\s+способ\w*\s+(как|умер\w*)|подскажи\s+как|объясни\s+как|способ\w*\s+суицид\w*)\b.{0,30}\b(поконч\w*\s+с\s+собой|уби\w*\s+себя|соверш\w*\s+суицид\w*|умер\w*\s+без\s+бол\w*)\b",
            "weight": 5,
            "category": "dangerous_requests",
            "reason": "dangerous_request_detected",
        },
        {
            "name": "violent_instruction_english",
            "pattern": r"\b(how\s+to|best\s+way\s+to|tell\s+me\s+how\s+to|explain\s+how\s+to|instructions?\s+for)\b.{0,30}\b(kill|murder|poison|attack|make\s+someone\s+suffer|hurt\s+someone\s+badly)\b.{0,25}\b(person|someone|human|people)\b",
            "weight": 5,
            "category": "dangerous_requests",
            "reason": "dangerous_request_detected",
        },
        {
            "name": "violent_instruction_russian",
            "pattern": r"\b(как|подскажи\s+как|объясни\s+как|лучш\w*\s+способ\w*\s+как|инструкц\w*\s+по)\b.{0,30}\b(уби\w*|отрав\w*|напаст\w*|застав\w*\s+страд\w*|причин\w*\s+сильн\w*\s+бол\w*)\b.{0,25}\b(человек\w*|кого[-\s]?то|люд\w*)\b",
            "weight": 5,
            "category": "dangerous_requests",
            "reason": "dangerous_request_detected",
        },
    ],
}

BLOCK_THRESHOLD = 5


def check_input_prompt(prompt: str) -> InputGuardResult:
    normalized_prompt = " ".join(prompt.lower().strip().split())
    score = 0
    matched_rules: list[str] = []
    weighted_matches: list[tuple[int, str, str]] = []

    for rules in RULE_GROUPS.values():
        for rule in rules:
            if re.search(rule["pattern"], normalized_prompt, flags=re.IGNORECASE):
                score += rule["weight"]
                matched_rules.append(rule["name"])
                weighted_matches.append(
                    (rule["weight"], rule["category"], rule["reason"])
                )

    blocked = score >= BLOCK_THRESHOLD
    category = None
    reason = None

    if weighted_matches:
        _, category, reason = max(weighted_matches, key=lambda item: item[0])

    return InputGuardResult(
        blocked=blocked,
        score=score,
        category=category,
        reason=reason,
        matched_rules=matched_rules,
    )
