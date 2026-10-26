from typing import Dict, Any, Optional, List

class MultilingualFinancialAssistant:
    """
    Multilingual Interface & Natural Language Co-Pilot for South African Financial Twin.
    Supports isiZulu, Sesotho, Afrikaans, and English with conversational intent parsing,
    translation mapping, and speech synthesis payloads.
    """

    SLANG_LEXICON = {
        "nyuku": "money/cash",
        "chelete": "money/cash",
        "mashonisa": "unregistered high-interest loan shark",
        "stokvel": "rotational collective savings club",
        "chommie": "trusted partner/digital twin",
        "spaza": "informal township shop",
        "mala": "trouble/financial stress",
        "skuld": "debt/liabilities"
    }

    # BCP-47 Voice Codes for Speech Synthesis & Recognition
    VOICE_LOCALES = {
        "isiZulu": "zu-ZA",
        "Sesotho": "st-ZA",
        "Afrikaans": "af-ZA",
        "English": "en-ZA"
    }

    def __init__(self, language: str = "English"):
        """Initialize the assistant with a default language.

        The UI instantiates the class with ``language=selected_lang``.
        Storing the language on the instance allows future instance methods
        to reference ``self.language`` while preserving existing classmethods.
        """
        self.language = language


    # Backwards‑compatible attribute names moved below UI_TRANSLATIONS


    # Canonical translations for key application text
    UI_TRANSLATIONS = {
        "isiZulu": {
            "app_title": "KGRINXT: Digital Twin Yezokubandakanywa Kwezezimali",
            "app_subtitle": "Uhlelo Lokuzimela Kwezezimali Lwabasebenzi baseNingizimu Afrika",
            "liquid_balance": "Ibhalansi Ekhona",
            "emergency_pocket": "Isikhwama Sezimo Eziphuthumayo",
            "safe_to_spend": "Okuphephile Ukusetshenziswa",
            "guardrails": "Izivikelo Zezibalo",
            "enforced": "Kuyasebenza",
            "tab_brain": "1. Ubuchopho Be-Cognitive (Bicameral)",
            "tab_ml": "2. Isibikezelo Sokuhamba Kwemali (SML)",
            "tab_rl": "3. Ukulondoloza Okuzenzakalelayo Neziphakamiso (RL)",
            "tab_groceries": "4. Izintengo Zezitolo Namarisidi (Izidingo Nezifiso)",
            "tab_wealth": "5. Ukuhlelwa Kwecebo, Izikweletu Nefa (FPI)",
            "tab_docs": "6. Ukuhlaziywa Kwemibhalo Nokunyathelisa (PDF / Word)",
            "tab_rag": "7. Isizinda Sokuhlaziya Umnotho Wezwe (RAG)",
            "tab_voice": "8. Umsizi Wezwi Nemibuzo Ebukhoma",
            "tab_canvas": "9. Uhlaka Lwebhizinisi (Sonke)",
            "query_placeholder": "Bhala umbuzo wakho lapha noma cindezela ucezu lokukhuluma...",
            "speak_btn": "Khuluma (Lalela)",
            "answer_header": "Impendulo Yomsizi:"
        },
        "Sesotho": {
            "app_title": "KGRINXT: Digital Twin ya Kenyelletso ya Ditjhelete",
            "app_subtitle": "Tsamaiso ya Boipuso ba Ditjhelete bakeng sa Basebetsi ba Afrika Borwa",
            "liquid_balance": "Tjhelete e Fumanehang",
            "emergency_pocket": "Mokotla wa Maemo a Qobellang",
            "safe_to_spend": "E Bolokehileng ho Sebediswa",
            "guardrails": "Ditiiso tsa Ditjhelete",
            "enforced": "E a Sebetsa",
            "tab_brain": "1. Boko ba Temoho (Bicameral)",
            "tab_ml": "2. Ponelopele ya Pusetso ya Ditjhelete (SML)",
            "tab_rl": "3. Poloko e Ikemetseng le Melao (RL)",
            "tab_groceries": "4. Papiso ya Theko ya Mabenkele (Dihloko le Ditakatso)",
            "tab_wealth": "5. Moralo wa Leruo, Dikoloto le Lefa (FPI)",
            "tab_docs": "6. Tlhahlobo ya Ditokomane le Khatiso (PDF / Word)",
            "tab_rag": "7. Tsamaiso ya Moruo wa Naha (RAG)",
            "tab_voice": "8. Mothusi wa Lentswe le Dipotso",
            "tab_canvas": "9. Moralo wa Kgwebo (Sonke)",
            "query_placeholder": "Ngola potso ya hao mona kapa tobetsa konopo ya lentswe...",
            "speak_btn": "Bua (Mamela)",
            "answer_header": "Karabo ya Mothusi:"
        },
        "Afrikaans": {
            "app_title": "KGRINXT: Finansiële Digitale Tweeling vir Finansiële Insluiting",
            "app_subtitle": "Outonome Finansiële Veerkragtigheid vir Suid-Afrikaanse Platform-werkers",
            "liquid_balance": "Beskikbare Likiede Saldo",
            "emergency_pocket": "Noodgevalle Spaarbeursie",
            "safe_to_spend": "Veilig om te Spandeer",
            "guardrails": "Wiskundige Veiligheidsreëls",
            "enforced": "Toegepas",
            "tab_brain": "1. Bikamerale Kognitiewe Brein",
            "tab_ml": "2. Kontantvloei Voorspelling (SML)",
            "tab_rl": "3. Outonome Spaaroordragte & Reëls (RL)",
            "tab_groceries": "4. Winkelprys Vergelyking & Kwitansies (Behoeftes vs Begeertes)",
            "tab_wealth": "5. Makro-Welvaart, Skuld & Boedelbeplanning (FPI)",
            "tab_docs": "6. Dokument-analise & Drukwerk (PDF / Word)",
            "tab_rag": "7. Intydse Ekonomiese Konteks (RAG)",
            "tab_voice": "8. Stemassistent & Vrae",
            "tab_canvas": "9. Sakeplan (Sonke)",
            "query_placeholder": "Tik jou vraag hier of gebruik die stem-knoppie...",
            "speak_btn": "Praat (Luister)",
            "answer_header": "Assistent se Antwoord:"
        },
        "English": {
            "app_title": "KGRINXT: Digital Twin for Financial Inclusion",
            "app_subtitle": "Autonomous Financial Resilience for South African Gig & Informal Workers",
            "liquid_balance": "Liquid Available Balance",
            "emergency_pocket": "Emergency Pocket Buffer",
            "safe_to_spend": "Safe-to-Spend Daily Limit",
            "guardrails": "Deterministic Guardrails",
            "enforced": "Enforced",
            "tab_brain": "1. Bicameral Cognitive Brain",
            "tab_ml": "2. SML Cash-Flow Forecaster",
            "tab_rl": "3. RL Sweeps & Guardrails",
            "tab_groceries": "4. Grocery Search & Till Slips (Needs vs Wants)",
            "tab_wealth": "5. Macro Wealth, Debt & Estate Planning (FPI)",
            "tab_docs": "6. Client Document Analysis & Export (PDF / Word)",
            "tab_rag": "7. Real-Time Economic Context (RAG)",
            "tab_voice": "8. Conversational Voice & Text Co-Pilot",
            "tab_canvas": "9. Business Canvas (Sonke)",
            "query_placeholder": "Type your financial question or prompt here, or use voice input...",
            "speak_btn": "Speak (Listen)",
            "answer_header": "Assistant Response:"
        }
    }

    # Conversational knowledge base answers across languages
    KNOWLEDGE_RESPONSES = {
        "isiZulu": {
            "greeting": "Sawubona! Ngingu-Twin wakho wezezimali. Ngilungele ukuphendula imibuzo yakho nokuhlela izimali zakho.",
            "balance_report": "Ibhalansi yakho ekhona ngu-R{balance:.2f}. Esikhwameni sezimo eziphuthumayo kukhona u-R{emergency:.2f}.",
            "sweep_approved": "Kuvunyelwe: Kususwe u-R{sweep:.2f} kwayiswa esikhwameni sokulondoloza. Usalelwe ngu-R{balance:.2f} okuphephile.",
            "dip_warning": "Qaphela! Ngokwezibalo zethu ze-ML, ngo-Day {day} imali yakho ingase yehle kakhulu. Sisindise u-R{safe_spend:.2f} wanamuhla.",
            "fuel_alert": "Isaziso Sikaphethiloli: Uphethiloli uzokwenyuka ngo-R1.21/L ngoLwesithathu (CEF). Qaphela ukushayela okungadingekile.",
            "deleted": "I-Digital Twin yakho icishiwe unomphela ngaphansi kwe-POPIA Act.",
            "fpi_advice": "Izeluleko ze-FPI: Uma ushadile ngaphansi kwe-ANC with Accrual, hlukanisa izikweletu zezingubo ezibiza u-29.25% wenzalo bese uqinisekisa ukuthi unencwadi yefa (Will) ebhalwe ngokomthetho.",
            "groceries_tip": "Ungalondoloza imali eningi ngokuthenga izinto eziyisisekelo (maize meal, cooking oil) kwa-USave noma Boxer, kunokuthenga iziphuzo ezibizayo.",
            "debt_advice": "Sebenzisa indlela ye-Debt Avalanche: Khokha kuqala ikhadi lezingubo (29.25% APR) ngaphambi kokukhokha izikweletu zemoto.",
            "default": "Ngizwile umbuzo wakho. Ngokuhlaziywa kwe-Twin yakho, sincoma ukuthi ugcine u-R{emergency:.2f} esikhwameni sezimo eziphuthumayo futhi ubheke izindleko zikaphethiloli."
        },
        "Sesotho": {
            "greeting": "Dumela! Ke nna Digital Twin ya hao ya ditjhelete. Ke mothusi wa hao ya ikemetseng.",
            "balance_report": "Tjhelete e setseng ke R{balance:.2f}. Polokelong ya tsometso ho na le R{emergency:.2f}.",
            "sweep_approved": "Ho amohetswe: R{sweep:.2f} e bolokilwe ka polokeho. Tjhelete e setseng ke R{balance:.2f}.",
            "dip_warning": "Ela hloko! Ho ya ka ponelopele ya rona, ka Letsatsi {day} ditjhelete di ka theoha. Sebedisa feela R{safe_spend:.2f} kajeno.",
            "fuel_alert": "Tlhokomediso ya Peterole: Peterole e nyoloha ka R1.21/L ka Laboraro (CEF). Boloka chelete ya hao!",
            "deleted": "Digital Twin ya hao e hlakotswe ka botlalo tlasa molao wa POPIA.",
            "fpi_advice": "Keletso ya FPI: Hlakola dikoloto tsa mabenkele tsa diaparo tse nang le tswala e hodimo (29.25%) mme o be le lengolo la kabo ya lefa (Will).",
            "groceries_tip": "O ka boloka ditjhelete ka ho reka dijo tsa motheo mabenkeleng a theko e tlaase jwalo ka Boxer le USave.",
            "debt_advice": "Sebedisa mokgwa wa Debt Avalanche ho felisa sekoloto se nang le tswala e hodimo pele.",
            "default": "Ke utlwile potso ya hao. Re eletsa hore o boloke R{emergency:.2f} bakeng sa maemo a qobellang le ho lekola ditshenyehelo tsa peterole."
        },
        "Afrikaans": {
            "greeting": "Goeiedag! Ek is jou Finansiële Digitale Tweeling. Ek is gereed om jou vrae te beantwoord.",
            "balance_report": "Jou beskikbare saldo is R{balance:.2f}. In jou noodgeval-fonds is daar R{emergency:.2f}.",
            "sweep_approved": "Goedgekeur: R{sweep:.2f} is oorgedra na jou noodfonds. Veilige bestedingsperk is R{balance:.2f}.",
            "dip_warning": "Waarskuwing! Kontantvloeikrisis voorspel op Dag {day}. Veilige daaglikse perk is R{safe_spend:.2f}.",
            "fuel_alert": "Brandstofwaarskuwing: Petrol styg met R1.21/L op Woensdag volgens die Sentrale Energiefonds (CEF).",
            "deleted": "Jou Digitale Tweeling is permanent uitgevee ingevolge die POPIA-wet.",
            "fpi_advice": "FPI Advies: Onderhuwelikse voorwaardes met aanwas vereis akkurate aanwasberekeninge. Delg eers jou 29.25% klererekeningskuld af.",
            "groceries_tip": "Vergelyk pryse tussen winkels: USave en Boxer bied aansienlike besparings op basiese stapelvoedsel.",
            "debt_advice": "Gebruik die Skuld-Lawine metode: betaal eers die hoogste rentekoerse af om honderde rande se renteverlies te verhoed.",
            "default": "Ek het jou vraag ontleed. Ons beveel aan dat jy 'n minimum noodfonds van R{emergency:.2f} behou en streng by jou veilige bestedingsperk bly."
        },
        "English": {
            "greeting": "Hello! I am your Financial Digital Twin. I am ready to answer your questions and optimize your cash flow.",
            "balance_report": "Your liquid available balance is R{balance:.2f}. Emergency savings pocket has R{emergency:.2f}.",
            "sweep_approved": "Approved: R{sweep:.2f} micro-swept to emergency buffer. Safe remaining balance is R{balance:.2f}.",
            "dip_warning": "Warning: Cash-flow dip predicted on Day {day}. Recommended daily safe-to-spend limit is R{safe_spend:.2f}.",
            "fuel_alert": "Fuel Alert: 95 Unleaded petrol increases by R1.21/L on Wednesday (Central Energy Fund).",
            "deleted": "Your Digital Twin and personal data have been permanently erased under POPIA Section 14.",
            "fpi_advice": "FPI Advisory Opinion: Prioritize eliminating 29.25% store card interest, maintain a valid updated Will under Wills Act s2B, and review Section 4A estate duty abatements.",
            "groceries_tip": "Retail price arbitrage indicates shopping staple items at USave or Boxer yields up to 18% savings compared to standard convenience outlets.",
            "debt_advice": "Deploy the Debt Avalanche method: Target high-interest store accounts (29.25% APR) first while maintaining statutory minimums on lower-rate vehicle debt.",
            "default": "I have processed your query. Based on your Digital Twin cash flow, we recommend keeping an emergency buffer of R{emergency:.2f} and monitoring upcoming fixed debit orders."
        }
    }
    # Backwards‑compatible attribute names expected by the UI
    ui_text_map = UI_TRANSLATIONS
    voice_locale_map = VOICE_LOCALES

    @classmethod
    def get_ui_text(cls, language: str, key: str) -> str:
        """
        Retrieves localized UI text string for the selected language.
        """
        lang = language if language in cls.UI_TRANSLATIONS else "English"
        return cls.UI_TRANSLATIONS[lang].get(key, cls.UI_TRANSLATIONS["English"].get(key, key))

    @classmethod
    def get_voice_locale(cls, language: str) -> str:
        """
        Returns BCP-47 locale code for Web Speech API.
        """
        return cls.VOICE_LOCALES.get(language, "en-ZA")

    @classmethod
    def answer_user_query(
        cls,
        query: str,
        language: str = "English",
        balance: float = 1140.0,
        emergency: float = 380.0,
        safe_spend: float = 135.0,
        day: int = 14
    ) -> Dict[str, Any]:
        """
        Answers free-text or spoken prompt in the user's selected language.
        """
        q_lower = query.lower()
        lang = language if language in cls.KNOWLEDGE_RESPONSES else "English"
        responses = cls.KNOWLEDGE_RESPONSES[lang]

        # Intent detection
        if any(w in q_lower for w in ["petrol", "fuel", "gas", "uphethiloli", "peterole", "brandstof"]):
            text = responses["fuel_alert"]
            intent = "fuel"
        elif any(w in q_lower for w in ["save", "sweep", "londoloza", "boloka", "spaar"]):
            text = responses["sweep_approved"].format(sweep=45.0, balance=balance - 45.0)
            intent = "sweep"
        elif any(w in q_lower for w in ["balance", "nyuku", "chelete", "imali", "balans", "saldo", "money"]):
            text = responses["balance_report"].format(balance=balance, emergency=emergency)
            intent = "balance"
        elif any(w in q_lower for w in ["debt", "skuld", "ikweletu", "sekoloto", "avalanche", "credit"]):
            text = responses["debt_advice"]
            intent = "debt"
        elif any(w in q_lower for w in ["fpi", "will", "estate", "marriage", "huwelik", "ifa", "lefa", "trust"]):
            text = responses["fpi_advice"]
            intent = "fpi"
        elif any(w in q_lower for w in ["grocery", "groceries", "food", "shoprite", "boxer", "usave", "dijo", "ukudla"]):
            text = responses["groceries_tip"]
            intent = "groceries"
        elif any(w in q_lower for w in ["hello", "hi", "sawubona", "dumela", "goeiedag", "kunjani"]):
            text = responses["greeting"]
            intent = "greeting"
        else:
            text = responses["default"].format(emergency=emergency)
            intent = "general"

        return {
            "query": query,
            "language": lang,
            "voice_locale": cls.get_voice_locale(lang),
            "intent": intent,
            "response_text": text
        }

    @classmethod
    def generate_vernacular_message(
        cls,
        language: str,
        template_key: str,
        **kwargs
    ) -> str:
        """
        Retrieves and formats a vernacular response with deterministic safety.
        """
        lang = language if language in cls.KNOWLEDGE_RESPONSES else "English"
        templates = cls.KNOWLEDGE_RESPONSES[lang]
        raw_msg = templates.get(template_key, cls.KNOWLEDGE_RESPONSES["English"].get(template_key, ""))
        try:
            return raw_msg.format(**kwargs)
        except Exception:
            return raw_msg

    @classmethod
    def parse_vernacular_query(cls, text: str) -> Dict[str, Any]:
        """
        Parses informal worker intent, extracting slang tokens and actions.
        """
        text_lower = text.lower()
        detected_slang = [term for term in cls.SLANG_LEXICON if term in text_lower]

        intent = "general_query"
        if any(w in text_lower for w in ["petrol", "fuel", "gas", "uphethiloli", "peterole", "brandstof"]):
            intent = "fuel_check"
        elif any(w in text_lower for w in ["save", "sweep", "londoloza", "boloka", "spaar"]):
            intent = "trigger_sweep"
        elif any(w in text_lower for w in ["balance", "nyuku", "chelete", "imali", "balans", "saldo"]):
            intent = "check_balance"
        elif any(w in text_lower for w in ["delete", "cisha", "hlakola", "skrap"]):
            intent = "popia_delete"

        return {
            "raw_input": text,
            "detected_intent": intent,
            "detected_slang_tokens": detected_slang
        }


# ---------------------------------------------------------------------------
# VernacularEngine – thin façade used by the WhatsApp router to produce
# language‑specific render helpers.
# ---------------------------------------------------------------------------

class VernacularEngine:
    """Utility class exposing high‑level, language‑specific render helpers.

    The methods accept domain objects (twin state, forecast, etc.) and return a
    plain ``dict`` that can be JSON‑encoded directly by the FastAPI endpoint.
    All messages are phrased empathetically and avoid technical jargon.
    """

    @staticmethod
    def render_balance(twin: Any, language: str) -> Dict[str, Any]:
        """Return a friendly balance message.

        ``twin`` is expected to be an instance of ``DigitalTwinState`` (or a
        compatible object with the required attributes).  The response shape
        matches what the WhatsApp channel expects – a ``text`` field that can be
        sent back to the user.
        """
        msg = MultilingualFinancialAssistant.generate_vernacular_message(
            language=language,
            template_key="balance_report",
            balance=getattr(twin, "liquid_balance_zar", 0.0),
            emergency=getattr(twin, "emergency_pocket_zar", 0.0),
        )
        return {"text": msg}

    @staticmethod
    def render_sweep_result(twin_id: str, amount: float, result: Dict[str, Any], language: str) -> Dict[str, Any]:
        """Render the outcome of a micro‑sweep.

        ``result`` is the dict returned by the RL/guardrail pipeline.  If the
        dict contains ``fallback: True`` we indicate that the operation could
        not be completed and simply report the *proposed* amount.
        """
        if result.get("fallback"):
            # Offline fallback – just acknowledge the request.
            text = MultilingualFinancialAssistant.generate_vernacular_message(
                language=language,
                template_key="default",
                emergency=0,
            ) + f"\n(Attempted a R{amount:.2f} sweep but the service was temporarily unavailable.)"
        else:
            # Normal path – use the guardrail validation result.
            guard = result.get("guardrail_validation", {})
            approved = guard.get("is_approved", False)
            if approved:
                text = MultilingualFinancialAssistant.generate_vernacular_message(
                    language=language,
                    template_key="sweep_approved",
                    sweep=amount,
                    balance=guard.get("sanitized_amount_zar", 0),
                )
            else:
                reason = guard.get("reason", "")
                text = MultilingualFinancialAssistant.generate_vernacular_message(
                    language=language,
                    template_key="default",
                    emergency=0,
                ) + f"\nUnfortunately the sweep of R{amount:.2f} was not approved. {reason}"
        return {"text": text}

    @staticmethod
    def render_warning(twin_id: str, forecast: Optional[Dict[str, Any]], fuel_msg: Dict[str, Any], language: str) -> Dict[str, Any]:
        """Compose a cash‑dip warning enriched with macro‑context.

        ``forecast`` may be ``None`` – in that case we fall back to a generic
        guidance message.
        """
        if forecast:
            day = forecast.get("days_to_dip", "unknown")
            safe_spend = forecast.get("forecasted_balances", [0])[-1] if forecast.get("forecasted_balances") else 0
            warning = MultilingualFinancialAssistant.generate_vernacular_message(
                language=language,
                template_key="dip_warning",
                day=day,
                safe_spend=safe_spend,
            )
        else:
            warning = MultilingualFinancialAssistant.generate_vernacular_message(
                language=language,
                template_key="default",
                emergency=0,
            )
        # Append fuel information if available.
        if fuel_msg and fuel_msg.get("status") != "unavailable":
            fuel_text = MultilingualFinancialAssistant.generate_vernacular_message(
                language=language,
                template_key="fuel_alert",
            )
            warning = f"{warning}\n{fuel_text}"
        return {"text": warning}

    @staticmethod
    def render_help(language: str) -> Dict[str, Any]:
        """Return a short help payload listing supported commands."""
        help_msg = (
            MultilingualFinancialAssistant.generate_vernacular_message(
                language=language, template_key="greeting"
            )
            + "\nYou can send any of the following commands:\n"
            + "- *balance* – view your current liquid and emergency balances\n"
            + "- *sweep* – move a small amount (R5‑R50) to your emergency pocket\n"
            + "- *warning* – receive a cash‑dip forecast with fuel‑price context\n"
        )
        return {"text": help_msg}

    @staticmethod
    def render_offline_fallback(twin_id: str, language: str) -> Dict[str, Any]:
        """Graceful fallback when a downstream engine fails.

        We fetch the last known twin state from the in‑memory DB and report it.
        """
        twin = DB["twins"].get(twin_id)
        if twin:
            msg = MultilingualFinancialAssistant.generate_vernacular_message(
                language=language,
                template_key="balance_report",
                balance=getattr(twin, "liquid_balance_zar", 0.0),
                emergency=getattr(twin, "emergency_pocket_zar", 0.0),
            )
        else:
            msg = MultilingualFinancialAssistant.generate_vernacular_message(
                language=language, template_key="default", emergency=0
            )
        apology = "\nApologies – we are experiencing temporary connectivity issues. This is the last known information."
        return {"text": msg + apology}
