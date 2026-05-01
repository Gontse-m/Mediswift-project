from deep_translator import GoogleTranslator
import re

def translate_content(text, target_language):
    """
    Translates text. Maps full language names (Zulu) to ISO codes (zu).
    """
    # 1. Clean the input
    if not text: 
        return ""
    clean_lang = target_language.lower().strip()
    # 2. English Check (Return early)
    if not clean_lang or clean_lang == 'english':
        return text
    # 3. Expanded Map Full Names to ISO Codes
    lang_map = {
        'zulu': 'zu',
        'xhosa': 'xh',  # Google uses 'xh' for isiXhosa
        'afrikaans': 'af',
        'english': 'en',
        'sotho': 'st',  # Southern Sotho
        'setswana': 'tn',  # Tswana
        'sepedi': 'nso',  # Northern Sotho/Sepedi
        'tsonga': 'ts',  # Xitsonga
        'swati': 'ss',  # siSwati
        'venda': 've'   # Tshivenda
    }
    lang_code = lang_map.get(clean_lang, 'en')  # Default to English if unknown
    print(f"🔄 Translating to {clean_lang} (code: {lang_code})...")  # Debug log
    
    # 4. CRITICAL: Clean formatting that breaks Google Translate for African langs
    text = re.sub(r'^[•\-\*]\s*', '', text, flags=re.MULTILINE)  # Strip bullets
    text = re.sub(r'\n\s*\n', '\n', text)  # Collapse empty lines
    text = text.strip()
    
    try:
        # 5. Split into lines/sentences (Google handles short chunks better for Zulu/Xhosa)
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        translated_lines = []
        for line in lines:
            if len(line) > 4000:  # Google's limit
                translated_lines.append(line)
                continue
            try:
                translator = GoogleTranslator(source='en', target=lang_code)
                translated = translator.translate(line)
                translated_lines.append(translated if translated else line)
                print(f"✅ Translated line: {line[:20]}... → {translated[:20]}...")  # Debug
            except Exception as line_e:
                print(f"⚠️ Line translation failed: {line_e}")
                translated_lines.append(line)  # Fallback to English
        
        result = '\n'.join(translated_lines)
        print(f"✅ Full translation complete for {clean_lang}")
        return result
        
    except Exception as e:
        print(f"❌ Translation Failed for '{clean_lang}' (Code: {lang_code}): {e}")
        return text  # Fallback to English