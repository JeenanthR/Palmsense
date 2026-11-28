"""i18n.py - English, Sinhala (සිංහල) and Tamil (தமிழ்) labels & offline report strings."""
from __future__ import annotations

LANGUAGES = {
    "en": "English",
    "si": "සිංහල (Sinhala)",
    "ta": "தமிழ் (Tamil)",
}

LANG_PROMPTS = {
    "en": "English",
    "si": "Sinhala (සිංහල, using Sinhala script)",
    "ta": "Tamil (தமிழ், using Tamil script)",
}

DISCLAIMER = {
    "en": ("Palmistry is a cultural and entertainment practice. It is not scientifically validated "
           "and must not be used for medical, financial, career or relationship decisions."),
    "si": ("හස්ත රේඛා ශාස්ත්‍රය සංස්කෘතික හා විනෝදාස්වාද ක්‍රමයකි. එය විද්‍යාත්මකව තහවුරු කර නොමැති අතර "
           "වෛද්‍ය, මූල්‍ය, වෘත්තීය හෝ සබඳතා තීරණ සඳහා භාවිතා නොකළ යුතුය."),
    "ta": ("கைரேகை சாஸ்திரம் ஒரு கலாச்சார மற்றும் பொழுதுபோக்கு முறையாகும். இது அறிவியல் ரீதியாக நிரூபிக்கப்படவில்லை; "
           "மருத்துவ, நிதி, தொழில் அல்லது உறவு முடிவுகளுக்கு இதைப் பயன்படுத்தக் கூடாது."),
}

REPORT_SECTIONS = {
    "en": [
        "Major Lines (Traditional Interpretation)",
        "Personality Themes",
        "Career & Professional Life",
        "Finance & Prosperity",
        "Relationships & Emotions",
        "Future Narrative (non-scientific)",
        "Left vs Right Palm",
        "Uncertainty & Limitations",
    ],
    "si": [
        "ප්‍රධාන රේඛා (සාම්ප්‍රදායික විග්‍රහය)",
        "පෞරුෂත්ව ලක්ෂණ",
        "වෘත්තීය සහ රැකියා ජීවිතය",
        "මූල්‍ය හා සෞභාග්‍යය",
        "සබඳතා සහ හැඟීම්",
        "අනාගත විස්තරය (විද්‍යාත්මක නොවේ)",
        "වම් සහ දකුණු අත්ල සැසඳීම",
        "අවිනිශ්චිතතා සහ සීමාවන්",
    ],
    "ta": [
        "முக்கிய ரேகைகள் (பாரம்பரிய விளக்கம்)",
        "ஆளுமைப் பண்புகள்",
        "தொழில் மற்றும் பணி வாழ்க்கை",
        "நிதி மற்றும் செழிப்பு",
        "உறவுகள் மற்றும் உணர்வுகள்",
        "எதிர்கால விவரிப்பு (அறிவியல் பூர்வமானதல்ல)",
        "இடது மற்றும் வலது உள்ளங்கை ஒப்பீடு",
        "நிச்சயமற்ற தன்மை மற்றும் வரம்புகள்",
    ],
}

LINE_NAMES = {
    "en": {"heart": "Heart line", "head": "Head line", "life": "Life line", "fate": "Fate line"},
    "si": {"heart": "හෘද රේඛාව", "head": "හිස් රේඛාව", "life": "ජීවන රේඛාව", "fate": "දෛව රේඛාව"},
    "ta": {"heart": "இதய ரேகை", "head": "தலை ரேகை", "life": "ஆயுள் ரேகை", "fate": "விதி ரேகை"},
}

HAND_NAMES = {
    "en": {"Left": "Left", "Right": "Right"},
    "si": {"Left": "වම්", "Right": "දකුණු"},
    "ta": {"Left": "இடது", "Right": "வலது"},
}

UI_STRINGS = {
    "en": {
        "not_visible": "not clearly visible in this photo - no reading given.",
        "tentative": "*(tentative - line is faint/uncertain)*",
        "observed": "observed",
        "palm": "palm",
        "future_note": "This is a traditional story for fun only - palm lines cannot predict future events.",
        "no_theme": "No clear traditional theme could be linked to the detected features.",
        "unsure_suffix": "could not be detected with high confidence.",
        "limit_1": "Line detection depends on lighting, focus and hand position; faint lines may be missed.",
        "limit_2": "Palm shape (element type) is an approximate measurement from the hand outline.",
        "disclaimer_label": "Disclaimer",
        "offline_kb_note": "Based on the observed computer-vision features and traditional palmistry knowledge base.",
    },
    "si": {
        "not_visible": "මෙම ඡායාරූපයේ පැහැදිලිව නොපෙනේ - විග්‍රහයක් ලබා නොදේ.",
        "tentative": "*(තාවකාලිකයි - රේඛාව අපැහැදිලිය)*",
        "observed": "නිරීක්ෂිත",
        "palm": "අත්ල",
        "future_note": "මෙය විනෝදාස්වාදය සඳහා පමණක් වූ සාම්ප්‍රදායික කතාවකි - අත් රේඛා මගින් අනාගතය පුරෝකථනය කළ නොහැක.",
        "no_theme": "හඳුනාගත් ලක්ෂණ සමඟ පැහැදිලි සාම්ප්‍රදායික තේමාවක් සම්බන්ධ කළ නොහැකි විය.",
        "unsure_suffix": "ඉහළ විශ්වාසනීයත්වයකින් හඳුනා ගැනීමට නොහැකි විය.",
        "limit_1": "රේඛා හඳුනාගැනීම ආලෝකය, නාභිගත වීම සහ අතේ පිහිටීම මත රඳා පවතී; සියුම් රේඛා මග හැරිය හැක.",
        "limit_2": "අත්ලේ හැඩය (මූලද්‍රව්‍ය වර්ගය) අතේ බාහිර රේඛාවෙන් ලබාගත් ආසන්න මිනුමකි.",
        "disclaimer_label": "වියාචනය",
        "offline_kb_note": "පරිගණක දෘෂ්ටි ලක්ෂණ සහ සාම්ප්‍රදායික හස්ත රේඛා දැනුම් පද්ධතිය මත පදනම් වේ.",
    },
    "ta": {
        "not_visible": "இந்தப் புகைப்படத்தில் தெளிவாகத் தெரியவில்லை - விளக்கம் வழங்கப்படவில்லை.",
        "tentative": "*(தற்காலிகமானது - ரேகை மங்கலாக உள்ளது)*",
        "observed": "கண்டறியப்பட்டது",
        "palm": "உள்ளங்கை",
        "future_note": "இது பொழுதுபோக்கிற்கான பாரம்பரிய கதை மட்டுமே - உள்ளங்கை ரேகைகள் எதிர்காலத்தை கணிக்க முடியாது.",
        "no_theme": "கண்டறியப்பட்ட அம்சங்களுடன் தெளிவான பாரம்பரிய கருப்பொருளை இணைக்க முடியவில்லை.",
        "unsure_suffix": "உயர் நம்பகத்தன்மையுடன் கண்டறிய முடியவில்லை.",
        "limit_1": "ரேகை கண்டறிதல் வெளிச்சம், கவனம் மற்றும் கையின் நிலையைப் பொறுத்தது; மெல்லிய ரேகைகள் தவறவிடப்படலாம்.",
        "limit_2": "உள்ளங்கை வடிவம் (பூத வகை) கையின் வெளிப்புற அமைப்பிலிருந்து கணிக்கப்பட்ட தோராயமான அளவீடாகும்.",
        "disclaimer_label": "பொறுப்புத் துறப்பு",
        "offline_kb_note": "கணினிப் பார்வை அம்சங்கள் மற்றும் பாரம்பரிய கைரேகை அறிவுத் தளத்தின் அடிப்படையில் உருவாக்கப்பட்டது.",
    },
}

STATUS_LABELS = {
    "en": {"Detected": "Detected", "Uncertain": "Uncertain", "Not clearly visible": "Not clearly visible"},
    "si": {"Detected": "හඳුනාගත්තා", "Uncertain": "අවිනිශ්චිතයි", "Not clearly visible": "පැහැදිලිව නොපෙනේ"},
    "ta": {"Detected": "கண்டறியப்பட்டது", "Uncertain": "நிச்சயமற்றது", "Not clearly visible": "தெளிவாகத் தெரியவில்லை"},
}

OFFLINE_LINE_SUMMARY = {
    "en": {
        "heart": "Traditionally linked to emotional expression, empathy, and how you approach relationships.",
        "head": "Traditionally associated with thinking style, curiosity, and decision-making.",
        "life": "Traditionally reflects vitality, daily energy, and adaptability to change.",
        "fate": "Traditionally connected to career direction, sense of purpose, and life milestones.",
    },
    "si": {
        "heart": "සාම්ප්‍රදායිකව හැඟීම් ප්‍රකාශනය, කරුණාව සහ සබඳතා පවත්වාගෙන යන ආකාරය සමඟ සම්බන්ධ වේ.",
        "head": "සාම්ප්‍රදායිකව සිතීමේ රටාව, කුතුහලය සහ තීරණ ගැනීමේ හැකියාව සමඟ බැඳී පවතී.",
        "life": "සාම්ප්‍රදායිකව ජීව ශක්තිය, දෛනික උද්‍යෝගය සහ වෙනස්කම් වලට අනුවර්තනය වීම පිළිබිඹු කරයි.",
        "fate": "සාම්ප්‍රදායිකව වෘත්තීය දිශානතිය, අරමුණු සහ ජීවිතයේ වැදගත් සන්ධිස්ථාන සමඟ සම්බන්ධ වේ.",
    },
    "ta": {
        "heart": "பாரம்பரியமாக உணர்வு வெளிப்பாடு, இரக்கம் மற்றும் உறவுகளை அணுகும் விதத்துடன் தொடர்புடையது.",
        "head": "பாரம்பரியமாக சிந்தனை முறை, ஆர்வம் மற்றும் முடிவெடுக்கும் திறனுடன் இணைக்கப்படுகிறது.",
        "life": "பாரம்பரியமாக உயிர் சக்தி, அன்றாட உற்சாகம் மற்றும் மாற்றங்களுக்கு ஏற்ப மாறும் திறனை பிரதிபலிக்கிறது.",
        "fate": "பாரம்பரியமாக தொழில் திசை, வாழ்க்கை நோக்கம் மற்றும் முக்கிய மைல்கல்களுடன் தொடர்புடையது.",
    },
}

OFFLINE_THEME_SUMMARY = {
    "en": {
        "personality": "Your palm shape and major lines suggest a balanced blend of thoughtfulness and practical action.",
        "career": "Steady focus and adaptability support long-term growth across changing roles.",
        "finance": "Careful planning and consistent effort are traditionally favoured over sudden risks.",
        "relationships": "Open communication and mutual trust are highlighted as key strengths.",
    },
    "si": {
        "personality": "ඔබේ අත්ලේ හැඩය සහ ප්‍රධාන රේඛා සිතීමේ හැකියාව සහ ප්‍රායෝගික ක්‍රියාකාරිත්වයේ සමබරතාවයක් පෙන්නුම් කරයි.",
        "career": "ස්ථාවර අවධානය සහ අනුවර්තනය වීමේ හැකියාව දිගුකාලීන වෘත්තීය දියුණුවට උපකාරී වේ.",
        "finance": "හදිසි අවදානම් වලට වඩා ප්‍රවේශම් සහගත සැලසුම් සහ අඛණ්ඩ උත්සාහය සාම්ප්‍රදායිකව අගය කෙරේ.",
        "relationships": "විවෘත සන්නිවේදනය සහ අන්‍යෝන්‍ය විශ්වාසය ප්‍රධාන ශක්තීන් ලෙස පෙන්නුම් කෙරේ.",
    },
    "ta": {
        "personality": "உங்கள் உள்ளங்கை வடிவம் மற்றும் முக்கிய ரேகைகள் சிந்தனைத் திறன் மற்றும் நடைமுறைச் செயலின் சமநிலையைக் காட்டுகின்றன.",
        "career": "நிலையான கவனம் மற்றும் சூழலுக்கு ஏற்ப மாறும் திறன் நீண்டகால தொழில் வளர்ச்சிக்கு உதவும்.",
        "finance": "திடீர் ஆபத்துகளை விட கவனமான திட்டமிடல் மற்றும் தொடர் முயற்சி பாரம்பரியமாக சிறப்பாகக் கருதப்படுகிறது.",
        "relationships": "திறந்த மனதுடனான உரையாடல் மற்றும் பரஸ்பர நம்பிக்கை முக்கிய பலங்களாகக் குறிப்பிடப்படுகின்றன.",
    },
}

