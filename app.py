#Made by _________________________
import base64
import datetime
import json
import os
import streamlit as st
import streamlit.components.v1 as components
from google import genai
from PIL import Image

st.set_page_config(page_title="Medication Safety", layout="centered")

LOGO_CANDIDATES = ["logo.png", "logo.jpg", "logo.jpeg"]

ICON_FILES = {
    "scanner": ["icon_scanner.png", "icon_scanner.jpg", "icon_scanner.jpeg"],
    "timetable": ["icon_timetable.png", "icon_timetable.jpg", "icon_timetable.jpeg"],
    "meds": ["icon_meds.png", "icon_meds.jpg", "icon_meds.jpeg"],
    "ai": ["icon_ai.png", "icon_ai.jpg", "icon_ai.jpeg"],
    "check": ["icon_check.png", "icon_check.jpg", "icon_check.jpeg"],
    "pharmacy": ["icon_pharmacy.png", "icon_pharmacy.jpg", "icon_pharmacy.jpeg"],
}

PAGES = ["Label Scanner", "Timetable & Reminders", "Med Search & Pharmacy", "Ask AI", "Saved Notes"]
DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]

# Built-in Arabic UI translations so labels ALWAYS translate immediately on any device
STATIC_AR_LABELS = {
    "Navigation": "التنقل",
    "Go to:": "الانتقال إلى:",
    "Background Gradient": "تدرج الخلفية",
    "Warm Ember": " برتقالي دافئ",
    "Cerulean Blue": "أسماوي",
    "Celestial": "بنفسجي غامق",
    "Emerald Teal": "زمردي",
    "Velvet Pink": "وردي مخملي",
    "Label Scanner": "ماسح ملصق الدواء",
    "Timetable & Reminders": "الجدول والتذكيرات",
    "Med Search & Pharmacy": "البحث عن دواء وصيدلية",
    "Ask AI": "اسأل الذكاء الاصطناعي",
    "Saved Notes": "الملاحظات المحفوظة",
    "Use Rear Camera": "استخدام الكاميرا الخلفية",
    "Open Live Camera": "فتح الكاميرا المباشرة",
    "Upload Photo": "رفع صورة",
    "Take a photo of the medicine(s)": "التقط صورة للدواء",
    "Don't have the medicine in hand? Type the medicine name instead": "ليس لديك الدواء حالياً؟ اكتب اسم الدواء بدلاً من ذلك",
    "Remember my details": "تذكر بياناتي",
    "Age": "العمر",
    "Weight": "الوزن",
    "Allergies": "الحساسية",
    "Blood pressure / oxygen notes": "ملاحظات ضغط الدم / الأكسجين",
    "Check": "فحص",
    "Add your API key on the left first.": "أدخل مفتاح API في القائمة الجانبية أولاً.",
    "Take a photo or type a medicine name first.": "التقط صورة أو اكتب اسم الدواء أولاً.",
    "Checking medication info... please wait": "جاري فحص معلومات الدواء... يرجى الانتظار",
    "Result": "النتيجة",
    "Add Meds to Course": "إضافة الأدوية إلى جدولي",
    "Added to your course timetable! Want to head over to the timetable now?": "تمت الإضافة إلى جدولك! هل تريد الانتقال إلى الجدول الآن؟",
    "Go to Timetable": "الانتقال إلى الجدول",
    "My Med Course": "أدويتي الحالية",
    "Add medicine to course": "أضف دواءً إلى الجدول",
    "Food timing": "وقت الطعام",
    "Auto (AI)": "تلقائي (ذكاء اصطناعي)",
    "Before food": "قبل الطعام",
    "After food": "بعد الطعام",
    "Before or after food": "قبل أو بعد الطعام",
    "Dosage (optional)": "الجرعة (اختياري)",
    "Add": "إضافة",
    "Please enter a medicine name first.": "يرجى إدخال اسم الدواء أولاً.",
    "Don't know the dosage?": "لا تعرف الجرعة؟",
    "Use Label Scanner": "استخدم ماسح الملصق",
    "No medications in your course yet. Add one above.": "لا توجد أدوية في قائمتك بعد. أضف دواءً أعلاه.",
    "Medicine": "الدواء",
    "Food Timing": "وقت الطعام",
    "Dosage": "الجرعة",
    "Check on Label Scanner": "افحص عبر الماسح",
    "Food timing choice": "اختيار وقت الطعام",
    "Remove": "حذف",
    "Weekly Timetable (Sun–Sat)": "الجدول الأسبوعي (الأحد – السبت)",
    "Compact view (hide empty hours)": "عرض مختصر (إخفاء الساعات الفارغة)",
    "Time": "الوقت",
    "Reminders & Upcoming Doses": "التذكيرات والجرعات القادمة",
    "Play sound & browser alert for current slot": "تشغيل صوت وتنبيه للجرعة الحالية",
    "Send Reminder Alert Now": "إرسال تنبيه التذكير الآن",
    "Medication Reminder": "تذكير بموعد الدواء",
    "No scheduled doses right now or coming up.": "لا توجد جرعات مجدولة حالياً أو قريباً.",
    "Mark Taken": "تم التناول",
    "Mark Not Taken": "إلغاء التناول",
    "Taken": "تم التناول",
    "AI Schedule Check": "فحص الجدول بالذكاء الاصطناعي",
    "Check Schedule with AI": "افحص الجدول بالذكاء الاصطناعي",
    "Add medicines to your course first.": "أضف أدوية إلى قائمتك أولاً.",
    "Checking counts and time gaps...": "جاري فحص عدد الجرعات والفواصل الزمنية...",
    "Search Medication": "البحث عن دواء",
    "Nearby Pharmacies": "صيدليات قريبة",
    "Medicine name (e.g., Panadol, Augmentin)": "اسم الدواء (مثل: بنادول، أوجمنتين)",
    "Search Med": "بحث عن الدواء",
    "Type a medicine name first.": "اكتب اسم الدواء أولاً.",
    "Searching...": "جاري البحث...",
    "Your current area or district (e.g., Al Olaya, Riyadh)": "منطقتك أو حيك الحالي (مثل: العليا، الرياض)",
    "Find Nearby Pharmacies": "البحث عن صيدليات قريبة",
    "Enter an area first.": "أدخل اسم المنطقة أولاً.",
    "Finding nearby pharmacies...": "جاري البحث عن صيدليات قريبة...",
    "Only medication & safe-use questions are answered here.": "تتم الإجابة هنا على الأسئلة المتعلقة بالأدوية والاستخدام الآمن فقط.",
    "Ask a question about your medicine or side effects": "اطرح سؤالاً حول دوائك أو آثاره الجانبية",
    "Ask AI Question": "اسأل الذكاء الاصطناعي",
    "Type a question first.": "اكتب سؤالاً أولاً.",
    "Thinking...": "جاري التفكير...",
    "Save to Notes": "حفظ في الملاحظات",
    "Saved to Notes!": "تم الحفظ في الملاحظات!",
    "You": "أنت",
    "AI": "الذكاء الاصطناعي",
    "Your saved medication AI responses.": "إجابات الذكاء الاصطناعي المحفوظة حول أدويتك.",
    "No saved notes yet. Ask AI on the Ask AI page and click Save to Notes.": "لا توجد ملاحظات محفوظة بعد. اسأل الذكاء الاصطناعي واضغط على حفظ في الملاحظات.",
    "Question": "السؤال",
    "AI Response": "إجابة الذكاء الاصطناعي",
    "Delete Note": "حذف الملاحظة",
    "Clear All Notes": "مسح جميع الملاحظات",
    "Sunday": "الأحد",
    "Monday": "الاثنين",
    "Tuesday": "الثلاثاء",
    "Wednesday": "الأربعاء",
    "Thursday": "الخميس",
    "Friday": "الجمعة",
    "Saturday": "السبت",
    "No medications scheduled in this slot yet.": "لا توجد أدوية مجدولة في هذا الوقت بعد.",
    "Not set (check Label Scanner)": "غير محددة (افحص عبر ماسح الملصق)",
    "Check label": "راجع الملصق",
    "Add Meds": "إضافة أدوية",
    "Add medicines to My Med Course first.": "أضف أدوية إلى قائمتك أولاً.",
    "All course medicines are already in this slot.": "جميع أدويتك مضافة بالفعل في هذا الوقت.",
    "Choose meds to add to this slot:": "اختر الأدوية لإضافتها إلى هذا الوقت:",
    "Select medications": "اختر الأدوية",
    "Done": "تم",
}

HOURS = [                                                                   #sorted into diff lines to make it easier to undrstnd
    "12am", "1am", "2am", "3am", "4am", "5am",
    "6am", "7am", "8am", "9am", "10am", "11am",
    "12pm", "1pm", "2pm", "3pm", "4pm", "5pm",
    "6pm", "7pm", "8pm", "9pm", "10pm", "11pm",
]

if "remember_details" not in st.session_state:
    st.session_state.remember_details = True                                # Keep it ticked by default to save the users info (weight,age,etc)

if "active_key_num" not in st.session_state:
    st.session_state["active_key_num"] = 1

if "current_page" not in st.session_state:                                    #st.session_state:  means smthn is in session rn
    st.session_state["current_page"] = "Label Scanner"

if "course_meds" not in st.session_state:
    st.session_state["course_meds"] = []

if "scanned_doses" not in st.session_state:
    st.session_state["scanned_doses"] = {}

if "schedule" not in st.session_state:
    st.session_state["schedule"] = {h: {d: [] for d in DAYS} for h in HOURS}

if "taken_doses" not in st.session_state:
    st.session_state["taken_doses"] = []

if "saved_notes" not in st.session_state:
    st.session_state["saved_notes"] = []

if "doubts" not in st.session_state:
    st.session_state["doubts"] = []

if "added_to_course_notice" not in st.session_state:
    st.session_state["added_to_course_notice"] = False

if "popup_slot" not in st.session_state:
    st.session_state["popup_slot"] = None

if "popup_add_open" not in st.session_state:
    st.session_state["popup_add_open"] = False

if "last_seen_cell" not in st.session_state:
    st.session_state["last_seen_cell"] = None

if "med_input_nonce" not in st.session_state:
    st.session_state["med_input_nonce"] = 0

if "scroll_top_nonce" not in st.session_state:
    st.session_state["scroll_top_nonce"] = 0

if "camera_facing" not in st.session_state:
    st.session_state["camera_facing"] = "environment"

if "show_live_camera" not in st.session_state:
    st.session_state["show_live_camera"] = False

if "show_photo_uploader" not in st.session_state:
    st.session_state["show_photo_uploader"] = False

if "lang_mode" not in st.session_state:
    st.session_state["lang_mode"] = "en"

if "ar_cache" not in st.session_state:
    st.session_state["ar_cache"] = {}

MODEL_NAME = "gemini-3.5-flash-lite"


def get_api_keys() -> list[str]:
    raw = st.session_state.get("multi_api_keys_input", default="")
    return [k.strip() for k in raw.splitlines() if k.strip()][:4]         #k.strip() -python func    #raw.splitlines() has another func #if k.strip() -exists
                                                                            #takes just 4 keys max/python slicing


def generate_with_keys(contents, model=MODEL_NAME):                      #PLAN B CODE to deal with APIs
    keys = get_api_keys()
    if not keys:
        raise ValueError("No API key provided.")

    start_num = st.session_state.get("active_key_num", 1)
    if start_num < 1 or start_num > len(keys):
        start_num = 1

    last_err = None
    for key_num in range(start_num, len(keys) + 1):
        key = keys[key_num - 1]
        try:
            client = genai.Client(api_key=key)
            resp = client.models.generate_content(model=model, contents=contents)
            st.session_state["active_key_num"] = key_num
            return resp
        except Exception as e:
            last_err = e

    raise last_err


def get_logo_file() -> str | None:
    for candidate in LOGO_CANDIDATES:                                       #checks if our img file is jpg , png , jpej
        if os.path.exists(candidate):
            return candidate
    return None


def render_brand_logo(width: int = 110):                                # width=width is the default python syntax #deafult value of int is 110
    logo_file = get_logo_file()
    if logo_file:
        st.image(logo_file, width=width)


def get_icon_file(icon_key: str) -> str | None:
    for candidate in ICON_FILES.get(icon_key, []):
        if os.path.exists(candidate):
            return candidate
    return None


def heading_with_icon(tag: str, text: str, icon_key: str, size: int = 60): 
    clean_text = text.strip()
    icon_path = get_icon_file(icon_key)
    if not icon_path:
        if tag == "h1":
            st.title(clean_text)
        elif tag == "h2":
            st.header(clean_text)
        else:
            st.subheader(clean_text)
        return

    ext = os.path.splitext(icon_path)[1].lower().lstrip(".")
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else "image/png"
    with open(icon_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("utf-8")

    st.markdown(
        f"<{tag} style='display:flex;align-items:center;gap:20px;'>"
        f"<img src='data:{mime};base64,{b64}' width='{size}' height='{size}' "
        f"style='border-radius:6px;object-fit:cover;flex-shrink:0;margin-right:4px;' />"
        f"<span style='margin-left:8px;'>{clean_text}</span>"
        f"</{tag}>",
        unsafe_allow_html=True,
    )


def scroll_to_top(nonce: int):                                             #nonce : num used once
    if nonce <= 0:
        return
    components.html(
        f"""                                                                 # this all is js code
        <script>
        // nonce: {nonce}
        try {{
            const doc = window.parent.document;
            doc.querySelectorAll('[data-testid="stAppViewContainer"], [data-testid="stMain"], section.main').forEach(el => {{
                el.scrollTo({{ top: 0, behavior: "instant" }});
            }});
            window.parent.scrollTo({{ top: 0, behavior: "instant" }});
        }} catch (e) {{}}
        </script>
        """,
        height=0,
    )


def apply_text_direction(lang_code: str):
    align_val = "right" if lang_code == "ar" else "left"                    #all of this to change the direction of the web application
    components.html(
        f"""                                                                # js code
        <script>
        try {{
            const p = window.parent;
            const d = p.document;
            d.documentElement.setAttribute("dir", "ltr");
            const mainBlock = d.querySelector('[data-testid="stMainBlockContainer"]');
            if (mainBlock) {{
                mainBlock.style.direction = "ltr";
                mainBlock.style.textAlign = "{align_val}";
            }}
        }} catch (e) {{}}
        </script>
        """,
        height=0,
    )


def prefer_rear_camera(facing_mode: str = "environment"):
    safe_facing = json.dumps(facing_mode)
    components.html(                                                      # js code again
        f"""
        <script>
        (function() {{
            const targetFacing = {safe_facing};
            const p = window.parent;
            const doc = p.document;

            // Force facingMode directly on first load without waiting for empty device labels
            const patchInputs = () => {{
                doc.querySelectorAll('input[type="file"]').forEach(inp => {{
                    inp.setAttribute("accept", "image/*");
                    inp.setAttribute("capture", targetFacing);
                }});
            }};
            patchInputs();

            [window, p].forEach(win => {{
                if (!win || !win.navigator || !win.navigator.mediaDevices || !win.navigator.mediaDevices.getUserMedia) return;
                const md = win.navigator.mediaDevices;
                if (!md.__origGetUserMedia) {{
                    md.__origGetUserMedia = md.getUserMedia.bind(md);
                }}
                md.__desiredFacing = targetFacing;

                md.getUserMedia = async function(constraints) {{
                    const desired = md.__desiredFacing || "environment";
                    if (!constraints || !constraints.video) {{
                        return md.__origGetUserMedia(constraints);
                    }}

                    const baseVideo = typeof constraints.video === "object" ? Object.assign({{}}, constraints.video) : {{}};
                    delete baseVideo.deviceId;

                    try {{
                        return await md.__origGetUserMedia(Object.assign({{}}, constraints, {{
                            video: Object.assign({{}}, baseVideo, {{ facingMode: {{ exact: desired }} }})
                        }}));
                    }} catch (e1) {{
                        try {{
                            return await md.__origGetUserMedia(Object.assign({{}}, constraints, {{
                                video: Object.assign({{}}, baseVideo, {{ facingMode: {{ ideal: desired }} }})
                            }}));
                        }} catch (e2) {{
                            return md.__origGetUserMedia(constraints);
                        }}
                    }}
                }};
            }});

            if (!doc.__camObserverAttached) {{
                doc.__camObserverAttached = true;
                const obs = new MutationObserver(() => patchInputs());
                obs.observe(doc.body, {{ childList: true, subtree: true }});
            }}
        }})();
        </script>
        """,
        height=0,
    )


def trigger_reminder_alert(title: str, body: str, play_beep: bool = True):
    safe_title = json.dumps(title)
    safe_body = json.dumps(body)
    beep_js = """
    try {
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        if (AudioCtx) {
            const ctx = new AudioCtx();
            if (ctx.state === "suspended") ctx.resume();
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();
            osc.type = "sine";
            osc.frequency.setValueAtTime(740, ctx.currentTime);
            gain.gain.setValueAtTime(0.12, ctx.currentTime);
            osc.connect(gain);
            gain.connect(ctx.destination);
            osc.start();
            osc.stop(ctx.currentTime + 0.25);
        }
    } catch (e) {}
    """ if play_beep else ""
    components.html(
        f"""
        <script>
        (function() {{
            const t = {safe_title};
            const b = {safe_body};
            {beep_js}
            try {{
                if ("Notification" in window) {{
                    if (Notification.permission === "granted") {{
                        new Notification(t, {{ body: b }});
                    }} else if (Notification.permission !== "denied") {{
                        Notification.requestPermission().then(perm => {{
                            if (perm === "granted") {{
                                new Notification(t, {{ body: b }});
                            }}
                        }});
                    }}
                }}
            }} catch (e) {{}}
        }})();
        </script>
        """,
        height=0,
    )


def translate_batch(strings: list[str], api_key_val: str = ""):
    if st.session_state["lang_mode"] != "ar" or not get_api_keys():          #if eng mode is in session , n there is no api key in there
        return

    missing = []                                                            #Creates an empty list to hold English strings that still need to be translated
    seen = set()                                                            #Creates an empty set (a collection of unique items only)
    for raw_s in strings:
        s = (raw_s or "").strip()
        if s and s not in STATIC_AR_LABELS and s not in st.session_state["ar_cache"] and s not in seen:   #if s (if s has a value that exists)
            seen.add(s)
            missing.append(s)                                               #missing is deleted later

    if not missing:
        return

    try:
        resp = generate_with_keys(
            model=MODEL_NAME,
            contents=(
                "Translate every string in this JSON list into clear, natural Arabic. "
                "Do NOT leave English translations for normal words; write Arabic script only. "
                "Keep each string concise so it fits cleanly on mobile screens. "
                "Return ONLY a valid JSON list of Arabic strings in the exact same order, with no markdown fences:\n"
                + json.dumps(missing, ensure_ascii=False)
            ),
        )

        raw = resp.text.strip()
        if raw.startswith("```"):
            raw = raw.strip("`")
            if raw.startswith("json"):
                raw = raw[4:].strip()

        translated_list = json.loads(raw)
        if isinstance(translated_list, list) and len(translated_list) == len(missing):
            for orig, ar_val in zip(missing, translated_list):
                if orig not in STATIC_AR_LABELS:
                    st.session_state["ar_cache"][orig] = str(ar_val).strip() # [orig] is the key here , st.session_state["ar_cache"] is the dictnry
    except Exception:
        pass


def tr(text: str):
    if not text:
        return text
    clean = text.strip()
    if st.session_state["lang_mode"] != "ar":
        return clean
    if clean in STATIC_AR_LABELS:
        return STATIC_AR_LABELS[clean]
    return st.session_state["ar_cache"].get(clean, clean)                  #first spot inside .get(first, second) is always the key to look up, and the second
                                                                            #spot is always the fallback value if that key isn't in the dictionary


def format_ai_prompt(instructions: str, ar_mode: bool) -> str:
    if ar_mode:
        return (
            f"{instructions}\n"
            "CRITICAL LANGUAGE RULE: Write your ENTIRE response in clear Arabic only. "
            "Do NOT write English sentences."
        )
    return instructions


def get_current_slot_info():                                               #Monday is 0 by default , sunday is 7 acc to the system
    now = datetime.datetime.now()                                           #module_name.ClassName.method_name()
    day_idx = (now.weekday() + 1) % 7
    hour_idx = now.hour
    return DAYS[day_idx], HOURS[hour_idx], day_idx, hour_idx


@st.dialog("Slot Medications")                                             #combines all the texts on buttons, list of meds aligned in time slots and
def show_slot_popup(slot_day, slot_hour, api_key_val=""):                  # meds in the med course list tht r added/not added
    meds_in_slot = st.session_state["schedule"][slot_hour][slot_day]
    popup_strings = list(meds_in_slot) + [m["name"] for m in st.session_state["course_meds"]]
    translate_batch(popup_strings, api_key_val)

    st.markdown(f"### {tr(slot_day)} — {slot_hour}")                      #displays formatted text

    if not meds_in_slot:
        st.caption(tr("No medications scheduled in this slot yet."))
    else:
        for m_name in list(meds_in_slot):                                   #m_name is a medicine currently sitting in a specific timetable slot
            med_info = next(                                                #m["name"] is a medicine saved in the med course list
                (m for m in st.session_state["course_meds"] if m["name"].lower() == m_name.lower()),
                None,
            )
            dose_val = st.session_state["scanned_doses"].get(m_name.lower(), "")
            if med_info:                                                    #options for timing of med
                dose_val = med_info["dosage"] or dose_val
                food_val = med_info["food_choice"] if med_info["food_mode"] == "Either" else med_info["food_mode"]
            else:
                food_val = "Check label"

            with st.container(border=True):
                st.markdown(f"**{tr('Medicine')}:** {tr(m_name)}")
                st.markdown(
                    f"**{tr('Dosage')}:** "
                    f"{tr(dose_val) if dose_val else tr('Not set (check Label Scanner)')}"
                )
                st.markdown(f"**{tr('Food Timing')}:** {tr(food_val)}")
                if st.button(
                    f"{tr('Remove')} {tr(m_name)}",
                    key=f"pop_rm_{slot_day}_{slot_hour}_{m_name}",
                ):
                    st.session_state["schedule"][slot_hour][slot_day] = [
                        x for x in st.session_state["schedule"][slot_hour][slot_day] if x != m_name
                    ]
                    st.rerun()

    st.divider()
    if st.button(tr("Add Meds"), key=f"pop_toggle_add_{slot_day}_{slot_hour}"):
        st.session_state["popup_add_open"] = not st.session_state["popup_add_open"]
        st.rerun()

    if st.session_state["popup_add_open"]:
        available_meds = [
            m["name"] for m in st.session_state["course_meds"]
            if m["name"] not in meds_in_slot
        ]
        if not st.session_state["course_meds"]:
            st.caption(tr("Add medicines to My Med Course first."))
        elif not available_meds:
            st.caption(tr("All course medicines are already in this slot."))
        else:
            st.markdown(f"**{tr('Choose meds to add to this slot:')}**")
            picked_meds = st.multiselect(
                tr("Select medications"),
                available_meds,
                key=f"pop_multi_{slot_day}_{slot_hour}",
                label_visibility="collapsed",
            )
            if picked_meds:
                changed = False
                for p_name in picked_meds:
                    if p_name not in st.session_state["schedule"][slot_hour][slot_day]:
                        st.session_state["schedule"][slot_hour][slot_day].append(p_name)
                        changed = True
                if changed:
                    st.rerun()

    if st.button(tr("Done"), key=f"pop_done_{slot_day}_{slot_hour}"):
        st.session_state["popup_slot"] = None
        st.session_state["popup_add_open"] = False
        st.rerun()


with st.sidebar:
    render_brand_logo(width=160)
    st.title(tr("Navigation"))
    page = st.radio(
        tr("Go to:"),
        PAGES,
        index=PAGES.index(st.session_state["current_page"]),
        format_func=tr,
    )
    if page != st.session_state["current_page"]:
        st.session_state["current_page"] = page
        st.session_state["popup_slot"] = None
        st.session_state["popup_add_open"] = False
        st.session_state["last_seen_cell"] = None
        st.session_state["scroll_top_nonce"] += 1

    theme = st.selectbox(
        tr("Background Gradient"),
        ["Velvet Pink", "Warm Ember", "Cerulean Blue", "Celestial", "Emerald Teal"],
        format_func=tr,
    )
    show_keys = st.checkbox("Show API keys", value=False, key="show_api_keys_toggle")
    if not show_keys:
        st.markdown(
            """
            <style>
            .st-key-multi_api_keys_input textarea {
                -webkit-text-security: disc !important;
                text-security: disc !important;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )
    st.text_area(
        "Paste up to 4 API keys (1 per line)",
        height=105,
        key="multi_api_keys_input",
        placeholder="Key 1\nKey 2\nKey 3\nKey 4",
    )

    active_keys = get_api_keys()
    if active_keys:
        shown_num = min(st.session_state.get("active_key_num", 1), len(active_keys))
        st.caption(f"Active API Key: #{shown_num} of {len(active_keys)}")
    else:
        st.caption("Active API Key: None entered")


def add_med_to_course(med_name_raw: str, dose_raw: str, food_choice_raw: str):
    clean_name = (med_name_raw or "").strip()
    if not clean_name:
        return

    raw_dose = (dose_raw or "").strip()
    saved_dose = raw_dose or st.session_state["scanned_doses"].get(clean_name.lower(), "")
    pre_food_val = food_choice_raw or "Auto (AI)"

    if pre_food_val == "Before food":
        food_mode = "Before food"
        food_choice = "Before food"
    elif pre_food_val == "After food":
        food_mode = "After food"
        food_choice = "After food"
    elif pre_food_val == "Before or after food":
        food_mode = "Either"
        food_choice = "Before or after food"
    else:
        food_mode = "Either"
        food_choice = "Before or after food"
        if get_api_keys():
            try:
                f_res = generate_with_keys(
                    model=MODEL_NAME,
                    contents=f"For '{clean_name}', reply with ONLY ONE word: BEFORE, AFTER, or EITHER.",
                )
                ans = f_res.text.strip().upper()
                if "BEFORE" in ans and "AFTER" not in ans:
                    food_mode = "Before food"
                    food_choice = "Before food"
                elif "AFTER" in ans and "BEFORE" not in ans:
                    food_mode = "After food"
                    food_choice = "After food"
            except Exception:
                pass

    st.session_state["course_meds"].append({
        "name": clean_name,
        "food_mode": food_mode,
        "food_choice": food_choice,
        "dosage": saved_dose,
    })
    st.session_state["med_input_nonce"] += 1
    st.session_state["last_seen_cell"] = "SUPPRESSED"
    st.session_state["popup_slot"] = None


scroll_to_top(st.session_state["scroll_top_nonce"])
apply_text_direction(st.session_state["lang_mode"])
prefer_rear_camera(st.session_state["camera_facing"])

if theme == "Emerald Teal":
    gradient = "linear-gradient(-45deg, #259477, #148c36, #0d5c47, #148c36, #259477)"
elif theme == "Cerulean Blue":
    gradient = "linear-gradient(-45deg, #83b8de, #2e6fe8, #216a9e, #2e6fe8, #83b8de)"
elif theme == "Celestial":
    gradient = "linear-gradient(-45deg, #6184d4, #8061d4, #a050cc, #0b1038, #6184d4)"
elif theme == "Velvet Pink":
    gradient = "linear-gradient(-45deg, #704353, #a1687c, #cc93a7, #a1687c, #704353)"
else:
    gradient = "linear-gradient(-45deg, #d3e67e, #d6b55a, #b84c1d, #d6b55a, #d3e67e)"

timetable_button_css = ""
if page == "Timetable & Reminders":
    timetable_button_css = """
    .stButton > button,
    [data-testid="stBaseButton-secondary"] {
        background-color: #ffffff !important;
        background: #ffffff !important;
        color: #0f172a !important;
        border: 1px solid #cbd5e1 !important;
        font-weight: 700 !important;
    }
    .stButton > button *,
    [data-testid="stBaseButton-secondary"] * {
        background: transparent !important;
        color: #0f172a !important;
    }
    .stButton > button:hover,
    [data-testid="stBaseButton-secondary"]:hover {
        background-color: #f1f5f9 !important;
        background: #f1f5f9 !important;
        color: #020617 !important;
    }
    .stMarkdown p, .stMarkdown li {
        font-weight: 500;
    }
    .stCaption {
        color: #cbd5e1 !important;
        font-weight: 500 !important;
    }
    """

ar_style_css = ""
if st.session_state["lang_mode"] == "ar":
    ar_style_css = """
    [data-testid="stMainBlockContainer"] p,
    [data-testid="stMainBlockContainer"] h1,
    [data-testid="stMainBlockContainer"] h2,
    [data-testid="stMainBlockContainer"] h3,
    [data-testid="stMainBlockContainer"] label,
    [data-testid="stMainBlockContainer"] .stCaption {
        text-align: right !important;
        line-height: 1.65 !important;
        word-break: normal !important;
        overflow-wrap: break-word !important;
    }
    """

st.markdown(
    f"""
    <style>
    @keyframes glideBg {{
        0% {{ background-position: 0% 50%; }}
        50% {{ background-position: 100% 50%; }}
        100% {{ background-position: 0% 50%; }}
    }}
    @keyframes whiteBlink {{
        0%, 100% {{
            background-color: #ffffff !important;
            background: #ffffff !important;
            color: #0f172a !important;
            box-shadow: 0 0 18px rgba(255, 255, 255, 0.95);
        }}
        50% {{
            background-color: #fde68a !important;
            background: #fde68a !important;
            color: #0f172a !important;
            box-shadow: 0 0 6px rgba(255, 255, 255, 0.45);
        }}
    }}
    .stApp {{
        background-color: #07090e;
        background-image: {gradient};
        background-size: 320% 320%;
        animation: glideBg 14s ease infinite;
        color: #f8fafc;
    }}
    [data-testid="stVerticalBlockBorderWrapper"] {{
        background: rgba(10, 14, 22, 0.78);
        border-radius: 12px;
    }}
    h1 {{ font-weight: 800 !important; }}
    h2, h3 {{ font-weight: 700 !important; }}
    label {{ font-weight: 600 !important; }}
    @media (max-width: 640px) {{
        [data-testid="stHorizontalBlock"] {{
            flex-wrap: wrap !important;
            gap: 0.5rem !important;
        }}
        [data-testid="stColumn"] {{
            min-width: 100% !important;
            flex: 1 1 100% !important;
        }}
        .stButton > button {{
            width: 100% !important;
            min-height: 44px !important;
        }}
    }}
    .st-key-go_to_timetable_blink button,
    .st-key-go_to_timetable_blink [data-testid="stBaseButton-secondary"] {{
        animation: whiteBlink 1.1s ease-in-out infinite;
        background-color: #ffffff !important;
        background: #ffffff !important;
        color: #0f172a !important;
        border: 2px solid #ffffff !important;
        font-weight: 800 !important;
    }}
    .st-key-go_to_timetable_blink button *,
    .st-key-go_to_timetable_blink [data-testid="stBaseButton-secondary"] * {{
        background: transparent !important;
        color: #0f172a !important;
    }}
    {timetable_button_css}
    {ar_style_css}
    </style>
    """,
    unsafe_allow_html=True,
)

top_spacer, top_btn_col = st.columns([5, 2])
with top_btn_col:
    if st.session_state["lang_mode"] == "en":
        if st.button("Translate to Arabic (العربية)", key="top_translate_ar", use_container_width=True):
            st.session_state["lang_mode"] = "ar"
            st.rerun()
    else:
        if st.button("English", key="top_translate_en", use_container_width=True):
            st.session_state["lang_mode"] = "en"
            st.rerun()

disclaimer_en = (
    "THIS IS NOT A DIAGNOSIS  \n"
    "PLEASE CONSULT A QUALIFIED DOCTOR OR PHARMACIST BEFORE TAKING ANY MEDICATION."
)
disclaimer_ar = (
    "هذا ليس تشخيصاً طبياً  \n"
    "يرجى استشارة طبيب أو صيدلي مؤهل قبل تناول أي دواء."
)
is_ar = st.session_state["lang_mode"] == "ar"
active_disclaimer = disclaimer_ar if is_ar else disclaimer_en

if page == "Label Scanner":
    translate_batch([line for line in st.session_state.get("last_scan_text", "").splitlines() if line.strip()])

    heading_with_icon("h1", tr("Label Scanner"), "scanner", size=60)

    with st.container(border=True):
        use_rear = st.toggle(
            tr("Use Rear Camera"),
            value=(st.session_state["camera_facing"] == "environment"),
            key="rear_cam_toggle",
        )
        new_facing = "environment" if use_rear else "user"
        if new_facing != st.session_state["camera_facing"]:
            st.session_state["camera_facing"] = new_facing
            prefer_rear_camera(new_facing)
            st.rerun()
        prefer_rear_camera(st.session_state["camera_facing"])

        # Collapse camera and upload widgets until tapped so the screen stays clean on mobile
        col_cam1, col_cam2 = st.columns(2)
        with col_cam1:
            if st.button(tr("Open Live Camera"), key="toggle_live_cam_btn"):
                st.session_state["show_live_camera"] = not st.session_state["show_live_camera"]
                prefer_rear_camera(st.session_state["camera_facing"])
                st.rerun()
        with col_cam2:
            if st.button(tr("Upload Photo"), key="toggle_photo_uploader_btn"):
                st.session_state["show_photo_uploader"] = not st.session_state["show_photo_uploader"]
                prefer_rear_camera(st.session_state["camera_facing"])
                st.rerun()

        native_photo = None
        if st.session_state["show_photo_uploader"]:
            prefer_rear_camera(st.session_state["camera_facing"])
            native_photo = st.file_uploader(
                tr("Upload Photo"),
                type=["png", "jpg", "jpeg", "webp"],
                key=f"native_cam_{st.session_state['camera_facing']}",
            )

        live_photo = None
        if st.session_state["show_live_camera"]:
            prefer_rear_camera(st.session_state["camera_facing"])
            live_photo = st.camera_input(
                tr("Take a photo of the medicine(s)"),
                key=f"cam_input_{st.session_state['camera_facing']}",
            )

        photo = native_photo or live_photo

        manual_med_name = st.text_input(
            tr("Don't have the medicine in hand? Type the medicine name instead"),
            value=st.session_state.get("manual_med_name", ""),
        )

    with st.container(border=True):
        save_info = st.checkbox(
            tr("Remember my details"),
            value=st.session_state.remember_details,
        )
        st.session_state.remember_details = save_info
        age = st.text_input(tr("Age"), value=st.session_state.get("age", ""))
        weight = st.text_input(tr("Weight"), value=st.session_state.get("weight", ""))
        allergies = st.text_input(tr("Allergies"), value=st.session_state.get("allergies", "None"))
        bp = st.text_input(tr("Blood pressure / oxygen notes"), value=st.session_state.get("bp", "None"))

    if st.button(tr("Check")):
        st.session_state["manual_med_name"] = manual_med_name
        st.session_state["added_to_course_notice"] = False
        if save_info:
            st.session_state.update({"age": age, "weight": weight, "allergies": allergies, "bp": bp})

        if not get_api_keys():
            st.error(tr("Add your API key on the left first."))
        elif not photo and not manual_med_name.strip():
            st.warning(tr("Take a photo or type a medicine name first."))
        else:
            with st.spinner(tr("Checking medication info... please wait")):
                base_prompt = (
                    "Read every medicine visible on the box, bottle, or name provided. "
                    "Put EACH item on its OWN separate line. Be short, direct, and simple. No intro.\n"
                    "Name of medication : <short>\n"
                    "Active ingredient : <short>\n"
                    f"Allergens to be aware about : <short for {allergies} and {bp}>\n"
                    f"Dosage  : <short approximate typical/general dose for age {age}, weight {weight}, or typical label range>"
                )
                prompt = format_ai_prompt(base_prompt, is_ar)
                if photo:
                    contents = [Image.open(photo), prompt]
                else:
                    contents = [f"Medication name: {manual_med_name.strip()}\n{prompt}"]

                reply = generate_with_keys(
                    model=MODEL_NAME,
                    contents=contents,
                )
                st.session_state["last_scan_text"] = reply.text
                if is_ar:
                    translate_batch([line for line in reply.text.splitlines() if line.strip()])
                st.rerun()

    if st.session_state.get("last_scan_text"):
        with st.container(border=True):
            st.subheader(tr("Result"))
            detected = []
            current_name = ""
            current_dose = ""
            seen_first_med = False
            for line in st.session_state["last_scan_text"].splitlines():
                if line.strip() != "":
                    low = line.lower().strip()
                    if low.startswith("name of medication") or low.startswith("اسم الدواء"):
                        if seen_first_med:
                            st.divider()
                        seen_first_med = True
                    st.write(tr(line))
                    if (low.startswith("name of medication") or low.startswith("اسم الدواء")) and ":" in line:
                        if current_name:
                            detected.append((current_name, current_dose))
                        current_name = line.split(":", 1)[1].strip()
                        current_dose = ""
                    elif (low.startswith("dosage") or low.startswith("الجرعة")) and ":" in line:
                        current_dose = line.split(":", 1)[1].strip()
            if current_name:
                detected.append((current_name, current_dose))

            if detected and st.button(tr("Add Meds to Course")):
                for med_name, med_dose in detected:
                    if med_dose:
                        st.session_state["scanned_doses"][med_name.lower()] = med_dose

                    matched = False
                    for m in st.session_state["course_meds"]:
                        if m["name"].lower() == med_name.lower():
                            if med_dose:
                                m["dosage"] = med_dose
                            matched = True
                            break

                    if not matched:
                        food_mode = "Either"
                        food_choice = "Before or after food"
                        if get_api_keys():
                            f_res = generate_with_keys(
                                model=MODEL_NAME,
                                contents=f"For '{med_name}', reply with ONLY ONE word: BEFORE, AFTER, or EITHER.",
                            )
                            ans = f_res.text.strip().upper()
                            if "BEFORE" in ans and "AFTER" not in ans:
                                food_mode = "Before food"
                                food_choice = "Before food"
                            elif "AFTER" in ans and "BEFORE" not in ans:
                                food_mode = "After food"
                                food_choice = "After food"

                        st.session_state["course_meds"].append({
                            "name": med_name,
                            "food_mode": food_mode,
                            "food_choice": food_choice,
                            "dosage": med_dose,
                        })

                st.session_state["added_to_course_notice"] = True
                st.rerun()

            if st.session_state.get("added_to_course_notice"):
                st.success(
                    tr("Added to your course timetable! Want to head over to the timetable now?")
                )
                if st.button(tr("Go to Timetable"), key="go_to_timetable_blink"):
                    st.session_state["current_page"] = "Timetable & Reminders"
                    st.session_state["added_to_course_notice"] = False
                    st.session_state["scroll_top_nonce"] += 1
                    st.rerun()

    st.warning(active_disclaimer)

elif page == "Timetable & Reminders":
    course_dynamic = []
    for item in st.session_state["course_meds"]:
        dose_val = item["dosage"] or st.session_state["scanned_doses"].get(item["name"].lower(), "")
        course_dynamic.extend([item["name"], dose_val])

    scheduled_dynamic = [
        m for h in HOURS for d in DAYS for m in st.session_state["schedule"][h][d]
    ]
    translate_batch(course_dynamic + scheduled_dynamic)

    heading_with_icon("h1", tr("Timetable & Reminders"), "timetable", size=60)

    nonce = st.session_state["med_input_nonce"]

    with st.container(border=True):
        st.subheader(tr("My Med Course"))
        c_name, c_food, c_dose, c_btn = st.columns([3, 2, 2, 1])
        new_med = c_name.text_input(tr("Add medicine to course"), key=f"new_med_input_{nonce}")
        pre_food = c_food.selectbox(
            tr("Food timing"),
            ["Auto (AI)", "Before food", "After food", "Before or after food"],
            format_func=tr,
            key=f"pre_food_input_{nonce}",
        )
        known_dose = c_dose.text_input(tr("Dosage (optional)"), key=f"new_dose_input_{nonce}")
        if c_btn.button(tr("Add"), key=f"add_med_btn_{nonce}"):
            if not new_med.strip():
                st.warning(tr("Please enter a medicine name first."))
            else:
                add_med_to_course(new_med, known_dose, pre_food)
                st.rerun()

        dose_help_col, dose_btn_col = st.columns([3, 2])
        dose_help_col.markdown(f'**{tr("Don\'t know the dosage?")}**')
        if dose_btn_col.button(tr("Use Label Scanner")):
            if new_med.strip():
                st.session_state["manual_med_name"] = new_med.strip()
            st.session_state["popup_slot"] = None
            st.session_state["popup_add_open"] = False
            st.session_state["current_page"] = "Label Scanner"
            st.session_state["scroll_top_nonce"] += 1
            st.rerun()

        st.divider()

        if not st.session_state["course_meds"]:
            st.caption(tr("No medications in your course yet. Add one above."))
        else:
            course_table_rows = []
            for item in st.session_state["course_meds"]:
                dose_val = item["dosage"] or st.session_state["scanned_doses"].get(item["name"].lower(), "")
                food_display = item["food_choice"] if item["food_mode"] == "Either" else item["food_mode"]
                course_table_rows.append({
                    tr("Medicine"): tr(item["name"]),
                    tr("Food Timing"): tr(food_display),
                    tr("Dosage"): tr(dose_val) if dose_val else tr("Check on Label Scanner"),
                })

            st.dataframe(course_table_rows, use_container_width=True, hide_index=True)

            for idx, item in enumerate(st.session_state["course_meds"]):
                dose_val = item["dosage"] or st.session_state["scanned_doses"].get(item["name"].lower(), "")
                col_info, col_extra, col_del = st.columns([4, 2, 1])
                col_info.markdown(f"**{tr(item['name'])}**")

                if item["food_mode"] == "Either":
                    choice = col_extra.selectbox(
                        tr("Food timing choice"),
                        ["Before or after food", "Before food", "After food"],
                        index=["Before or after food", "Before food", "After food"].index(item["food_choice"]),
                        format_func=tr,
                        key=f"food_sel_{idx}",
                        label_visibility="collapsed",
                    )
                    st.session_state["course_meds"][idx]["food_choice"] = choice
                elif not dose_val:
                    if col_extra.button(tr("Use Label Scanner"), key=f"scan_dose_{idx}"):
                        st.session_state["manual_med_name"] = item["name"]
                        st.session_state["popup_slot"] = None
                        st.session_state["popup_add_open"] = False
                        st.session_state["current_page"] = "Label Scanner"
                        st.session_state["scroll_top_nonce"] += 1
                        st.rerun()

                if col_del.button(tr("Remove"), key=f"del_course_{idx}"):
                    removed_name = item["name"]
                    st.session_state["course_meds"].pop(idx)
                    for h in HOURS:
                        for d in DAYS:
                            st.session_state["schedule"][h][d] = [
                                m for m in st.session_state["schedule"][h][d] if m != removed_name
                            ]
                    st.rerun()

    with st.container(border=True):
        st.subheader(f"⏰ {tr('Weekly Timetable (Sun–Sat)')}")
        compact = st.checkbox(tr("Compact view (hide empty hours)"), value=False)

        table_hours = []
        table_rows = []
        for h in HOURS:
            has_med = any(len(st.session_state["schedule"][h][d]) > 0 for d in DAYS)
            if not compact or has_med:
                table_hours.append(h)
                row = {tr("Time"): h}
                for d in DAYS:
                    meds_here = st.session_state["schedule"][h][d]
                    row[tr(d)] = ", ".join(tr(m) for m in meds_here) if meds_here else "-"
                table_rows.append(row)

        if not table_rows:
            table_hours = HOURS
            for h in HOURS:
                row = {tr("Time"): h}
                for d in DAYS:
                    row[tr(d)] = "-"
                table_rows.append(row)

        event = st.dataframe(
            table_rows,
            use_container_width=True,
            hide_index=True,
            on_select="rerun",
            selection_mode="single-cell",
        )

        clicked_cells = event.selection.cells if event and event.selection else []
        if clicked_cells:
            r_idx, c_name = clicked_cells[0]
            slot_hour = table_hours[r_idx] if r_idx < len(table_hours) else "8am"
            ar_to_day = {tr(d): d for d in DAYS}
            slot_day = c_name if c_name in DAYS else ar_to_day.get(c_name)
            cell_key = (slot_day, slot_hour)

            if slot_day and st.session_state["last_seen_cell"] != cell_key:
                st.session_state["last_seen_cell"] = cell_key
                st.session_state["popup_slot"] = (slot_day, slot_hour)
                st.session_state["popup_add_open"] = False

        if st.session_state["popup_slot"]:
            p_day, p_hour = st.session_state["popup_slot"]
            show_slot_popup(p_day, p_hour)

        st.divider()
        st.subheader(tr("Reminders & Upcoming Doses"))
        curr_day, curr_hour, d_idx, h_idx = get_current_slot_info()
        sound_alert = st.checkbox(tr("Play sound & browser alert for current slot"), value=True)

        upcoming_items = []
        for offset in range(7 * 24):
            total_h = (d_idx * 24 + h_idx + offset) % (7 * 24)
            chk_day = DAYS[total_h // 24]
            chk_hour = HOURS[total_h % 24]
            for m_name in st.session_state["schedule"][chk_hour][chk_day]:
                upcoming_items.append((chk_day, chk_hour, m_name, offset == 0))
            if len(upcoming_items) >= 6:
                break

        if not upcoming_items:
            st.caption(tr("No scheduled doses right now or coming up."))
        else:
            now_meds = [m for day_n, hr_n, m, is_now in upcoming_items if is_now]
            if now_meds:
                st.info(f"{tr(curr_day)} — {curr_hour}: {', '.join(tr(m) for m in now_meds)}")
                if st.button(tr("Send Reminder Alert Now")):
                    trigger_reminder_alert(
                        tr("Medication Reminder"),
                        f"{tr(curr_day)} {curr_hour}: {', '.join(tr(m) for m in now_meds)}",
                        play_beep=sound_alert,
                    )

            for r_day, r_hour, r_med, _ in upcoming_items:
                dose_key = f"{r_day}_{r_hour}_{r_med}"
                is_taken = dose_key in st.session_state["taken_doses"]
                c_rem, c_act = st.columns([4, 2])
                status_badge = f" — {tr('Taken')}" if is_taken else ""
                c_rem.write(f"**{tr(r_day)} ({r_hour})** — {tr(r_med)}{status_badge}")
                if not is_taken:
                    if c_act.button(tr("Mark Taken"), key=f"taken_{dose_key}"):
                        st.session_state["taken_doses"].append(dose_key)
                        st.rerun()
                else:
                    if c_act.button(tr("Mark Not Taken"), key=f"untaken_{dose_key}"):
                        st.session_state["taken_doses"] = [
                            k for k in st.session_state["taken_doses"] if k != dose_key
                        ]
                        st.rerun()

        st.divider()
        heading_with_icon("h3", tr("AI Schedule Check"), "check", size=60)
        if st.button(tr("Check Schedule with AI")):
            if not get_api_keys():
                st.error(tr("Add your API key on the left first."))
            elif not st.session_state["course_meds"]:
                st.warning(tr("Add medicines to your course first."))
            else:
                slots = [
                    f"{d} {h}: {', '.join(st.session_state['schedule'][h][d])}"
                    for h in HOURS
                    for d in DAYS
                    if st.session_state["schedule"][h][d]
                ]
                with st.spinner(tr("Checking counts and time gaps...")):
                    base_audit = (
                        "Check this weekly med schedule (Sun–Sat, 12am–11pm) in 4 short plain lines:\n"
                        f"Course: {st.session_state['course_meds']}\n"
                        f"Slots: {slots if slots else 'None'}\n"
                        "Note any med appearing too many/few times, gaps between doses that look too close, "
                        "and before/after food timing."
                    )
                    audit = generate_with_keys(
                        model=MODEL_NAME,
                        contents=format_ai_prompt(base_audit, is_ar),
                    )
                st.write(audit.text)

    st.warning(active_disclaimer)

elif page == "Med Search & Pharmacy":
    heading_with_icon("h1", tr("Med Search & Pharmacy"), "meds", size=60)

    with st.container(border=True):
        st.subheader(f"🔍 {tr('Search Medication')}")
        med_query = st.text_input(tr("Medicine name (e.g., Panadol, Augmentin)"))
        if st.button(tr("Search Med")):
            if not get_api_keys():
                st.error(tr("Add your API key on the left first."))
            elif med_query.strip() == "":
                st.warning(tr("Type a medicine name first."))
            else:
                with st.spinner(tr("Searching...")):
                    base_med_prompt = (
                        f"Short plain summary for {med_query} (no intro):\n"
                        "Common use : <short>\n"
                        "Active ingredient : <short>\n"
                        "Key caution : <short>"
                    )
                    res = generate_with_keys(
                        model=MODEL_NAME,
                        contents=format_ai_prompt(base_med_prompt, is_ar),
                    )
                for line in res.text.splitlines():
                    if line.strip() != "":
                        st.write(line)

    with st.container(border=True):
        st.subheader(tr("Nearby Pharmacies"))
        area = st.text_input(tr("Your current area or district (e.g., Al Olaya, Riyadh)"))
        if st.button(tr("Find Nearby Pharmacies")):
            if not get_api_keys():
                st.error(tr("Add your API key on the left first."))
            elif area.strip() == "":
                st.warning(tr("Enter an area first."))
            else:
                with st.spinner(tr("Finding nearby pharmacies...")):
                    pharmacy_prompt = (
                        f"List up to 5 well-known pharmacies or pharmacy options commonly found near '{area.strip()}'. "
                        "Put each on its own short plain line (name and area/note). "
                        "Keep it brief and note to verify exact hours/location on Maps. No intro."
                    )
                    p_res = generate_with_keys(
                        model=MODEL_NAME,
                        contents=format_ai_prompt(pharmacy_prompt, is_ar),
                    )
                for line in p_res.text.splitlines():
                    if line.strip() != "":
                        st.write(line)

    st.warning(active_disclaimer)

elif page == "Ask AI":
    translate_batch(
        [q_item for q_item, _ in st.session_state.get("doubts", [])]
        + [a_item for _, a_item in st.session_state.get("doubts", [])]
    )

    heading_with_icon("h1", tr("Ask AI"), "ai", size=60)
    st.caption(tr("Only medication & safe-use questions are answered here."))

    with st.container(border=True):
        q = st.text_input(tr("Ask a question about your medicine or side effects"))
        if st.button(tr("Ask AI Question")):
            if not get_api_keys():
                st.error(tr("Add your API key on the left first."))
            elif q.strip() == "":
                st.warning(tr("Type a question first."))
            else:
                with st.spinner(tr("Thinking...")):
                    med_only_prompt = (
                        "You are a medication information assistant ONLY. "
                        "Answer ONLY questions about medications, active ingredients, dosages, side effects, "
                        "food/drug interactions, or taking scheduled doses. "
                        "If the user asks anything unrelated to medications (such as math, coding, general trivia, "
                        "or everyday tasks), politely decline and say you only answer medication questions. "
                        f"Keep the reply to 2 short sentences.\nUser question: {q}"
                    )
                    ans = generate_with_keys(
                        model=MODEL_NAME,
                        contents=format_ai_prompt(med_only_prompt, is_ar),
                    )
                st.session_state["doubts"].append((q, ans.text))

        for idx, (q_item, a_item) in enumerate(st.session_state["doubts"]):
            st.divider()
            st.write(f"**{tr('You')}:** {tr(q_item)}")
            st.write(f"**{tr('AI')}:** {tr(a_item)}")
            if st.button(tr("Save to Notes"), key=f"save_note_{idx}"):
                st.session_state["saved_notes"].append({
                    "question": q_item,
                    "answer": a_item,
                })
                st.success(tr("Saved to Notes!"))

    st.warning(active_disclaimer)

elif page == "Saved Notes":
    notes_dynamic = []
    for n in st.session_state["saved_notes"]:
        notes_dynamic.extend([n.get("question", ""), n.get("answer", "")])
    translate_batch(notes_dynamic)

    st.title(tr("Saved Notes"))
    st.caption(tr("Your saved medication AI responses."))

    if not st.session_state["saved_notes"]:
        with st.container(border=True):
            st.write(
                tr("No saved notes yet. Ask AI on the Ask AI page and click Save to Notes.")
            )
    else:
        if st.button(tr("Clear All Notes")):
            st.session_state["saved_notes"] = []
            st.rerun()

        for idx, note in enumerate(st.session_state["saved_notes"]):
            with st.container(border=True):
                st.markdown(f"**{tr('Question')}:** {tr(note['question'])}")
                st.markdown(f"**{tr('AI Response')}:** {tr(note['answer'])}")
                if st.button(tr("Delete Note"), key=f"del_note_{idx}"):
                    st.session_state["saved_notes"].pop(idx)
                    st.rerun()

    st.warning(active_disclaimer)
