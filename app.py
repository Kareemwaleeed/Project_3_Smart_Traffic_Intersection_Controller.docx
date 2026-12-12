import streamlit as st
import streamlit.components.v1 as components
import time
import random
from collections import deque
import heapq
import pandas as pd
from datetime import datetime

# --- إعدادات الصفحة ---
st.set_page_config(
    page_title="Horus University | Live Smart Traffic & Disaster Grid",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- قاموس الترجمة ---
LANG = {
    "en": {
        "uni_name": "HORUS UNIVERSITY — FACULTY OF ARTIFICIAL INTELLIGENCE",
        "title": "🚦 Smart Traffic & Live Disaster Response Grid",
        "subtitle": "Real-Time Collision Simulation, Casualty Assessment & Automated Multi-Unit Dispatch",
        "sidebar_title": "🎛️ Live Simulation Controls",
        "auto_run": "🔄 Auto-Simulation Mode (Live)",
        "next_step": "▶️ Step Forward (1 Cycle)",
        "trigger_live_btn": "💥 Trigger Live Road Accident!",
        "em_header": "🚨 Manual Disaster Dispatch",
        "em_select": "Select Target Lane:",
        "em_btn": "🚨 Dispatch Unit Now",
        "reset_btn": "🗑️ Reset System",
        "m_waiting": "Vehicles in Queue",
        "m_passed": "Vehicles Cleared",
        "m_rescued": "Emergencies Resolved",
        "m_status": "Grid Status",
        "status_em": "🚨 LIVE EMERGENCY RESPONSE",
        "status_normal": "🟢 AI ADAPTIVE TRAFFIC",
        "tab_sim": "🛣️ Live Road & Intersection",
        "tab_analytics": "📊 Analytics & Live Logs",
        "tab_algo": "🧠 Data Structures & Logic",
        "lane_title": "Lane",
        "green_txt": "🟢 GREEN (FLOW)",
        "red_txt": "🔴 RED (WAIT)",
        "em_txt": "🚨 PRIORITY CORRIDOR",
        "empty_road": "Clear",
        "road_header": "🛣️ Live Interactive Highway & Emergency Response Simulation",
        "team_footer": "Developed by Data Science Team — Horus University Egypt (2026)"
    },
    "ar": {
        "uni_name": "جامعة حورس — كلية الذكاء الاصطناعي",
        "title": "🚦 نظام المرور الذكي والاستجابة الحية للكوارث",
        "subtitle": "محاكاة حية للتصادمات، تقييم الإصابات والوفيات، وتوجيه وحدات الإنقاذ آلياً",
        "sidebar_title": "🎛️ لوحة التحكم الحية",
        "auto_run": "🔄 تشغيل تلقائي مستمر (Auto Live)",
        "next_step": "▶️ تشغيل دورة واحدة",
        "trigger_live_btn": "💥 قم بحادثة حية الآن على الطريق!",
        "em_header": "🚨 إرسال بلاغ طوارئ يدوي",
        "em_select": "اختر المسار:",
        "em_btn": "🚨 إرسال الوحدة فوراً",
        "reset_btn": "🗑️ إعادة ضبط النظام",
        "m_waiting": "السيارات المنتظرة",
        "m_passed": "السيارات التي عبرت",
        "m_rescued": "الحوادث التي تم إنقاذها",
        "m_status": "حالة الشبكة",
        "status_em": "🚨 استجابة طوارئ حية",
        "status_normal": "🟢 تدفق مروري ذكي",
        "tab_sim": "🛣️ الشارع الحي والتقاطع",
        "tab_analytics": "📊 التحليلات وسجل القرارات",
        "tab_algo": "🧠 هياكل البيانات والخوارزمية",
        "lane_title": "مسار",
        "green_txt": "🟢 خضراء (مرور)",
        "red_txt": "🔴 حمراء (انتظار)",
        "em_txt": "🚨 مسار طوارئ مفتوح",
        "empty_road": "فارغ",
        "road_header": "🛣️ محاكاة الشارع الحي وتدخل وحدات الإنقاذ (مطافي / إسعاف / شرطة)",
        "team_footer": "تطوير فريق قسم علوم البيانات — جامعة حورس مصر (2026)"
    }
}

# --- تنسيق CSS ---
st.markdown("""
    <style>
    .stApp { background-color: #0b0f19; color: #e2e8f0; }
    .uni-banner {
        background: linear-gradient(90deg, #1e3a8a 0%, #0f172a 50%, #1e3a8a 100%);
        padding: 10px 18px;
        border-radius: 10px;
        border: 1px solid #3b82f6;
        text-align: center;
        font-weight: 800;
        letter-spacing: 1.5px;
        color: #93c5fd;
        margin-bottom: 12px;
        font-size: 14px;
    }
    .signal-card {
        padding: 12px 15px;
        border-radius: 12px;
        margin-bottom: 10px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.4);
    }
    .green-card { background-color: #064e3b; border: 2px solid #10b981; color: #ecfdf5; }
    .red-card { background-color: #450a0a; border: 2px solid #ef4444; color: #fef2f2; }
    .em-card {
        background: linear-gradient(135deg, #7f1d1d 0%, #991b1b 100%);
        border: 2px solid #facc15;
        color: #ffffff;
        box-shadow: 0 0 20px rgba(250, 204, 21, 0.5);
    }
    .vehicle-strip {
        background-color: rgba(0, 0, 0, 0.35);
        padding: 6px 10px;
        border-radius: 8px;
        margin-top: 6px;
        font-size: 22px;
        min-height: 42px;
        letter-spacing: 2px;
    }
    .incident-alert-box {
        background: linear-gradient(135deg, #450a0a 0%, #1e1b4b 100%);
        border: 2px solid #f59e0b;
        border-radius: 14px;
        padding: 14px 18px;
        margin-bottom: 14px;
        box-shadow: 0 0 25px rgba(245, 158, 11, 0.35);
    }
    .log-box {
        background-color: #111827;
        border: 1px solid #374151;
        border-radius: 8px;
        padding: 12px;
        font-family: monospace;
        font-size: 13px;
        max-height: 240px;
        overflow-y: auto;
    }
    </style>
""", unsafe_allow_html=True)

# --- تهيئة المتغيرات ---
defaults = {
    "lanes": {
        "North": deque(["🚗", "🚙", "🚕"]),
        "South": deque(["🚗", "🚌"]),
        "East": deque(["🚗", "🚙", "🚗", "🚚"]),
        "West": deque(["🚗", "🚕"])
    },
    "wait_cycles": {"North": 1, "South": 2, "East": 0, "West": 1},
    "emergency_heap": [],
    "active_scene": None,
    "scene_timer": 0,
    "pending_report": None,
    "active_lane": "East",
    "total_passed": 0,
    "incidents_resolved": 0,
    "history": [],
    "logs": [f"[{datetime.now().strftime('%H:%M:%S')}] Horus University Live Traffic Grid Ready."]
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

def add_log(msg):
    timestamp = datetime.now().strftime("%H:%M:%S")
    st.session_state.logs.insert(0, f"[{timestamp}] {msg}")
    if len(st.session_state.logs) > 30:
        st.session_state.logs.pop()

def spawn_vehicles(prob=0.5):
    vehicles = ["🚗", "🚙", "🚕", "🚌", "🚚"]
    for lane in st.session_state.lanes:
        if random.random() < prob:
            st.session_state.lanes[lane].append(random.choice(vehicles))

def trigger_random_accident():
    lane = random.choice(["North", "South", "East", "West"])
    st.session_state.pending_report = {
        "lane": lane,
        "has_fire": True,
        "time": datetime.now().strftime("%H:%M:%S")
    }
    st.session_state.active_scene = {
        "type": "CRASH",
        "lane": lane,
        "has_fire": True,
        "injured": 0,
        "fatalities": 0,
        "units": ["🚓"],
    }
    st.session_state.scene_timer = 0
    heapq.heappush(st.session_state.emergency_heap, (2, time.time(), lane, "🚓", "Police Unit"))
    st.session_state.lanes[lane].appendleft("🚓")
    add_log(f"💥 LIVE COLLISION on {lane} Lane! Police 🚓 securing scene. Awaiting casualty assessment...")

def confirm_casualties(lane, injured_count, fatalities_count, has_fire):
    units_dispatched = ["🚓"]
    
    if injured_count > 0 or fatalities_count > 0:
        heapq.heappush(st.session_state.emergency_heap, (1, time.time(), lane, "🚑", "Horus Ambulance"))
        st.session_state.lanes[lane].appendleft("🚑")
        units_dispatched.append("🚑")
        add_log(f"🚑 CASUALTY REPORT ({injured_count} Injured, {fatalities_count} Fatalities) on {lane}! Horus Ambulance dispatched.")

    if has_fire:
        heapq.heappush(st.session_state.emergency_heap, (1, time.time(), lane, "🚒", "Fire Brigade"))
        st.session_state.lanes[lane].appendleft("🚒")
        units_dispatched.append("🚒")
        add_log(f"🚒 FIRE ALERT on {lane}! Fire Truck spraying high-pressure water cannons.")

    st.session_state.active_scene = {
        "type": "RESCUE_ACTIVE",
        "lane": lane,
        "has_fire": has_fire,
        "injured": injured_count,
        "fatalities": fatalities_count,
        "units": units_dispatched,
    }
    st.session_state.scene_timer = 3  # 3 دورات كاملة عشان تشوف المطافي بترش مايه بوضوح
    st.session_state.pending_report = None

def select_optimal_lane():
    if st.session_state.emergency_heap:
        _, _, em_lane, _, _ = st.session_state.emergency_heap[0]
        return em_lane, True
    
    scores = {}
    for lane, q in st.session_state.lanes.items():
        scores[lane] = -1 if len(q) == 0 else (len(q) * 2 + st.session_state.wait_cycles[lane])
    return max(scores, key=scores.get), False

def run_simulation_cycle():
    chosen_lane, is_emergency = select_optimal_lane()
    st.session_state.active_lane = chosen_lane
    
    for lane in st.session_state.lanes:
        st.session_state.wait_cycles[lane] = 0 if lane == chosen_lane else st.session_state.wait_cycles[lane] + 1

    cleared = 0
    for _ in range(4):
        if st.session_state.lanes[chosen_lane]:
            v = st.session_state.lanes[chosen_lane].popleft()
            cleared += 1
            if v in ["🚑", "🚒", "🚓"] and st.session_state.emergency_heap:
                _, _, _, unit_icon, unit_name = heapq.heappop(st.session_state.emergency_heap)
                st.session_state.incidents_resolved += 1
                add_log(f"✅ {unit_name} {unit_icon} cleared {chosen_lane} Lane!")

    if st.session_state.active_scene and not st.session_state.pending_report:
        if st.session_state.scene_timer > 1:
            st.session_state.scene_timer -= 1
            # في آخر دورة بس النار بتطفي وتتحول لدخان أبيض بعد ما المايه رشت عليها دورتين
            if st.session_state.scene_timer == 1:
                st.session_state.active_scene["has_fire"] = False
        else:
            add_log(f"🛣️ Road cleared on {st.session_state.active_scene['lane']} Lane! Normal traffic flow resumed.")
            st.session_state.active_scene = None
            st.session_state.scene_timer = 0

    st.session_state.total_passed += cleared
    spawn_vehicles()
    st.session_state.history.append({
        "Cycle": len(st.session_state.history) + 1,
        "North": len(st.session_state.lanes["North"]),
        "South": len(st.session_state.lanes["South"]),
        "East": len(st.session_state.lanes["East"]),
        "West": len(st.session_state.lanes["West"]),
    })

def render_live_road(active_lane, is_em, scene):
    light_color = "#facc15" if (is_em or scene) else "#10b981"
    light_glow = "0 0 25px #facc15" if (is_em or scene) else "0 0 20px #10b981"
    
    if scene:
        banner_txt = f"🚨 LIVE INCIDENT ON {scene['lane'].upper()} LANE — UNITS DEPLOYED: {' '.join(scene['units'])}"
    else:
        banner_txt = f"🟢 LIVE TRAFFIC FLOW — GREEN CORRIDOR: {active_lane.upper()} LANE"

    scene_elements = ""
    if scene:
        fire_html = '<div class="fire-flame">🔥</div>' if scene["has_fire"] else '<div class="smoke-cloud">💨</div>'
        victim_html = '<div class="victim-icon">🤕</div>' if (scene["injured"] > 0 or scene["fatalities"] > 0) else ""
        
        scene_elements += f"""
        <div class="accident-zone">
            <div class="crashed-cars">🚗💥🚙</div>
            {fire_html}
            {victim_html}
            <div class="zone-tag">ACCIDENT ZONE ({scene['lane']})</div>
        </div>
        """
        if "🚒" in scene["units"]:
            # تيار مايه واضح وقوي طالع من مقدمة المطافي لحد النار
            water_stream = '<div class="water-jet">💦💦💦</div>' if scene["has_fire"] else ""
            scene_elements += f"""
            <div class="firetruck-wrapper">
                <div class="truck-body">🚒</div>
                {water_stream}
            </div>
            """
        if "🚑" in scene["units"]:
            scene_elements += '<div class="unit-ambulance">🚑</div>'
        if "🚓" in scene["units"]:
            scene_elements += '<div class="unit-police">🚓</div>'
    else:
        scene_elements = """
        <div class="live-car c1">🚗</div>
        <div class="live-car c2">🚙</div>
        <div class="live-car c3">🚕</div>
        <div class="live-car c4">🚌</div>
        """

    road_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <style>
        body {{ margin: 0; background: transparent; font-family: 'Segoe UI', sans-serif; overflow: hidden; }}
        .road-container {{
            position: relative;
            width: 100%;
            height: 220px;
            background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
            border-radius: 16px;
            border: 2px solid #334155;
            overflow: hidden;
            box-shadow: inset 0 0 35px rgba(0,0,0,0.85);
        }}
        .sky-hud {{
            position: absolute;
            top: 10px;
            left: 15px;
            right: 15px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            z-index: 20;
        }}
        .hud-badge {{
            background: rgba(15, 23, 42, 0.9);
            border: 1px solid {light_color};
            color: {light_color};
            padding: 5px 14px;
            border-radius: 20px;
            font-size: 13px;
            font-weight: bold;
            box-shadow: {light_glow};
        }}
        .horus-tag {{
            color: #93c5fd;
            font-size: 12px;
            font-weight: bold;
            background: rgba(30, 58, 138, 0.7);
            padding: 4px 12px;
            border-radius: 12px;
            border: 1px solid #3b82f6;
        }}
        .asphalt {{
            position: absolute;
            bottom: 0;
            width: 100%;
            height: 135px;
            background: #1f2937;
            border-top: 4px solid #64748b;
            border-bottom: 6px solid #475569;
        }}
        .lane-divider {{
            position: absolute;
            top: 64px;
            width: 200%;
            height: 4px;
            background: repeating-linear-gradient(90deg, #f8fafc 0px, #f8fafc 35px, transparent 35px, transparent 70px);
            animation: moveRoad 2s linear infinite;
            opacity: 0.65;
        }}
        @keyframes moveRoad {{
            0% {{ transform: translateX(0); }}
            100% {{ transform: translateX(-70px); }}
        }}
        .traffic-pole {{
            position: absolute;
            right: 36%;
            bottom: 132px;
            width: 8px;
            height: 48px;
            background: #94a3b8;
            z-index: 10;
        }}
        .traffic-box {{
            position: absolute;
            top: -28px;
            left: -10px;
            width: 28px;
            height: 32px;
            background: #020617;
            border-radius: 6px;
            border: 2px solid #475569;
            display: flex;
            justify-content: center;
            align-items: center;
        }}
        .signal-bulb {{
            width: 16px;
            height: 16px;
            border-radius: 50%;
            background: {light_color};
            box-shadow: {light_glow};
            animation: blink 0.8s infinite alternate;
        }}
        @keyframes blink {{
            from {{ opacity: 0.7; transform: scale(0.92); }}
            to {{ opacity: 1; transform: scale(1.12); }}
        }}
        .live-car {{
            position: absolute;
            font-size: 38px;
            transform: scaleX(-1);
            animation: drive 5.5s linear infinite;
        }}
        .c1 {{ bottom: 72px; animation-duration: 4.8s; }}
        .c2 {{ bottom: 16px; animation-duration: 6.2s; animation-delay: 1.2s; }}
        .c3 {{ bottom: 72px; animation-duration: 5.5s; animation-delay: 2.6s; }}
        .c4 {{ bottom: 16px; animation-duration: 7.0s; animation-delay: 3.8s; }}
        @keyframes drive {{
            0% {{ left: -8%; }}
            100% {{ left: 108%; }}
        }}
        .accident-zone {{
            position: absolute;
            right: 5%;
            bottom: 22px;
            text-align: center;
            z-index: 12;
        }}
        .crashed-cars {{ font-size: 40px; animation: shake 0.5s infinite alternate; }}
        @keyframes shake {{ from {{ transform: rotate(-2deg); }} to {{ transform: rotate(2deg); }} }}
        .fire-flame {{ position: absolute; top: -24px; left: 16px; font-size: 42px; animation: flicker 0.35s infinite alternate; z-index: 13; }}
        .smoke-cloud {{ position: absolute; top: -22px; left: 18px; font-size: 34px; opacity: 0.75; }}
        @keyframes flicker {{ from {{ transform: scale(0.9); }} to {{ transform: scale(1.22); }} }}
        .victim-icon {{ position: absolute; bottom: -4px; left: -26px; font-size: 32px; animation: pulseVictim 0.7s infinite alternate; }}
        @keyframes pulseVictim {{ from {{ transform: scale(0.9); }} to {{ transform: scale(1.15); }} }}
        .zone-tag {{ background: #dc2626; color: white; font-size: 10px; font-weight: bold; padding: 2px 7px; border-radius: 4px; margin-top: 2px; }}

        /* حاوية المطافي والمايه بدون عكس الإحداثيات */
        .firetruck-wrapper {{
            position: absolute;
            bottom: 66px;
            display: flex;
            align-items: center;
            z-index: 15;
            animation: moveFireTruck 1.5s ease-out forwards;
        }}
        .truck-body {{
            font-size: 48px;
            transform: scaleX(-1); /* نعكس أيقونة العربية بس */
        }}
        .water-jet {{
            font-size: 30px;
            margin-left: 6px;
            letter-spacing: 3px;
            animation: sprayWater 0.3s infinite alternate;
            filter: drop-shadow(0 0 10px #38bdf8);
        }}
        @keyframes moveFireTruck {{
            0% {{ left: -5%; }}
            100% {{ left: 66%; }}
        }}
        @keyframes sprayWater {{
            0% {{ opacity: 0.5; transform: scale(0.9) translateX(0px); }}
            100% {{ opacity: 1; transform: scale(1.18) translateX(12px); }}
        }}

        .unit-ambulance {{ position: absolute; bottom: 14px; font-size: 44px; transform: scaleX(-1); z-index: 16; filter: drop-shadow(0 0 10px #facc15); animation: moveAmbulance 1.6s ease-out forwards; }}
        @keyframes moveAmbulance {{ 0% {{ left: -10%; }} 100% {{ left: 72%; }} }}
        .unit-police {{ position: absolute; bottom: 72px; font-size: 40px; transform: scaleX(-1); z-index: 14; animation: movePolice 1.4s ease-out forwards; }}
        @keyframes movePolice {{ 0% {{ left: -5%; }} 100% {{ left: 52%; }} }}
    </style>
    </head>
    <body>
        <div class="road-container">
            <div class="sky-hud">
                <div class="hud-badge">{banner_txt}</div>
                <div class="horus-tag">🎓 HORUS UNIV. EMERGENCY AI</div>
            </div>
            <div class="traffic-pole">
                <div class="traffic-box"><div class="signal-bulb"></div></div>
            </div>
            <div class="asphalt">
                <div class="lane-divider"></div>
                {scene_elements}
            </div>
        </div>
    </body>
    </html>
    """
    components.html(road_html, height=230)

# --- الشريط الجانبي ---
with st.sidebar:
    selected_lang = st.radio("🌐 Language / اللغة", ["English", "العربية"], horizontal=True)
    L = LANG["en"] if selected_lang == "English" else LANG["ar"]
    
    st.divider()
    st.header(L["sidebar_title"])
    
    auto_mode = st.toggle(L["auto_run"], value=True)
    
    if st.button(L["trigger_live_btn"], type="primary", use_container_width=True):
        trigger_random_accident()
        
    if st.button(L["next_step"], use_container_width=True):
        run_simulation_cycle()

    st.divider()
    st.subheader(L["em_header"])
    manual_lane = st.selectbox(L["em_select"], ["North", "South", "East", "West"])
    c_f, c_i = st.columns(2)
    m_fire = c_f.checkbox("🔥 Fire", value=True)
    m_inj = c_i.checkbox("🤕 Injury", value=True)
    if st.button(L["em_btn"], use_container_width=True):
        confirm_casualties(manual_lane, 2 if m_inj else 0, 0, m_fire)

    st.divider()
    if st.button(L["reset_btn"], use_container_width=True):
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        st.rerun()

# --- الهيدر الثابت ---
st.markdown(f'<div class="uni-banner">🎓 {L["uni_name"]}</div>', unsafe_allow_html=True)
st.title(L["title"])
st.caption(L["subtitle"])

interval = 2.5 if (auto_mode and not st.session_state.pending_report) else None

@st.fragment(run_every=interval)
def live_dashboard_fragment():
    if auto_mode and not st.session_state.pending_report:
        run_simulation_cycle()

    # مربع بلاغ التصادم التفاعلي
    if st.session_state.pending_report:
        rep = st.session_state.pending_report
        st.markdown(f"""
            <div class="incident-alert-box">
                <h4 style="margin:0; color:#fbbf24;">🚨 بلاغ تصادم حي في مسار {rep['lane']} (Live Collision Detected!)</h4>
                <p style="margin:5px 0 0 0; font-size:14px;">حدد حالة الركاب الآن لتوجيه إسعاف جامعة حورس والمطافي فوراً:</p>
            </div>
        """, unsafe_allow_html=True)
        
        col_q1, col_q2, col_q3, col_q4 = st.columns([1.2, 1.2, 1.2, 1.4])
        inj_num = col_q1.number_input("🤕 عدد المصابين (Injured):", min_value=0, max_value=10, value=2)
        fat_num = col_q2.number_input("🕯️ عدد الوفيات (Fatalities):", min_value=0, max_value=10, value=0)
        fire_chk = col_q3.checkbox("🔥 يوجد اشتعال / حريق", value=True)
        
        with col_q4:
            st.write("")
            if st.button("🚑 إرسال وحدات الإنقاذ فوراً!", type="primary", use_container_width=True):
                confirm_casualties(rep["lane"], inj_num, fat_num, fire_chk)
                st.rerun(scope="fragment")

    # الإحصائيات العلوية
    active_lane, is_em = select_optimal_lane()
    total_q = sum(len(q) for q in st.session_state.lanes.values())

    m1, m2, m3, m4 = st.columns(4)
    m1.metric(L["m_waiting"], f"{total_q} 🚗")
    m2.metric(L["m_passed"], f"{st.session_state.total_passed} ✅")
    m3.metric(L["m_rescued"], f"{st.session_state.incidents_resolved} 🛡️")
    m4.metric(L["m_status"], L["status_em"] if (is_em or st.session_state.active_scene) else L["status_normal"])

    # التبويبات
    tab1, tab2, tab3 = st.tabs([L["tab_sim"], L["tab_analytics"], L["tab_algo"]])

    with tab1:
        col_left, col_right = st.columns(2)
        layout_map = [("North", col_left), ("South", col_left), ("East", col_right), ("West", col_right)]
        
        for lane_name, container in layout_map:
            with container:
                q_items = list(st.session_state.lanes[lane_name])
                has_unit = any(u in q_items for u in ["🚑", "🚒", "🚓"])
                is_active = (lane_name == active_lane)
                
                if has_unit:
                    card_style, badge = "em-card", L["em_txt"]
                elif is_active:
                    card_style, badge = "green-card", L["green_txt"]
                else:
                    card_style, badge = "red-card", L["red_txt"]
                    
                vehicles_visual = "".join(q_items) if q_items else f"<span style='font-size:14px; opacity:0.7;'>{L['empty_road']}</span>"
                
                st.markdown(f"""
                    <div class="signal-card {card_style}">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <span style="font-size:17px; font-weight:bold;">🧭 {lane_name} {L['lane_title']}</span>
                            <span style="font-size:13px; font-weight:bold;">{badge}</span>
                        </div>
                        <div class="vehicle-strip">{vehicles_visual}</div>
                    </div>
                """, unsafe_allow_html=True)

        st.subheader(L["road_header"])
        render_live_road(active_lane, is_em, st.session_state.active_scene)

    with tab2:
        c_chart, c_logs = st.columns([3, 2])
        with c_chart:
            if st.session_state.history:
                df = pd.DataFrame(st.session_state.history).set_index("Cycle")
                st.line_chart(df)
        with c_logs:
            logs_html = "<br>".join(st.session_state.logs)
            st.markdown(f'<div class="log-box">{logs_html}</div>', unsafe_allow_html=True)

    with tab3:
        st.markdown("""
        ### 🧠 Live Incident Escalation & Multi-Priority Queue Architecture
        * **Stage 1 (Collision Detection):** When a live collision occurs (`💥`), a Police unit (`🚓`) is pushed to the Min-Heap at **Priority #2** to secure the lane while awaiting casualty assessment.
        * **Stage 2 (Dynamic Casualty Escalation):** Once injuries (`🤕`), fatalities, or fire (`🔥`) are confirmed, **Horus University Ambulance (`🚑`)** and **Fire Brigade (`🚒`)** are escalated to **Priority #1** in the Binary Min-Heap (`heapq`), preempting all normal traffic queues in $O(\\log N)$ time.
        """)

    st.caption(f"🏛️ {L['team_footer']}")

live_dashboard_fragment()
