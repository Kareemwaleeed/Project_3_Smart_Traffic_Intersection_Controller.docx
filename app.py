#include <iostream>
#include <string>
#include <vector>
#include <deque>
#include <queue>
#include <map>
#include <sstream>
#include <ctime>
#include <cstdlib>
#include <algorithm>

// مكتبات السوكت المدمجة في الويندوز لتشغيل واجهة الويب بدون أي مكتبات خارجية
#ifdef _WIN32
    #include <winsock2.h>
    #include <ws2tcpip.h>
    #pragma comment(lib, "ws2_32.lib")
#else
    #include <sys/socket.h>
    #include <netinet/in.h>
    #include <unistd.h>
#endif

using namespace std;

// --- 1. هياكل البيانات والكلاسات (Data Structures & OOP) ---

struct EmergencyEvent {
    int priority;          // 1 = طوارئ قصوى (إسعاف / مطافي)، 2 = شرطة
    long timestamp;
    string lane;
    string unitIcon;
    string unitName;

    // ترتيب Min-Heap: الرقم الأصغر له الأولوية الأعلى
    bool operator>(const EmergencyEvent& other) const {
        if (priority != other.priority)
            return priority > other.priority;
        return timestamp > other.timestamp;
    }
};

struct ActiveScene {
    bool active = false;
    string lane = "";
    bool hasFire = false;
    int injured = 0;
    int fatalities = 0;
    vector<string> units;
    int timer = 0;
};

struct PendingReport {
    bool active = false;
    string lane = "";
    bool hasFire = false;
};

class SmartTrafficController {
private:
    // استخدام std::deque لتمثيل طوابير السيارات في كل اتجاه O(1)
    map<string, deque<string>> lanes;
    map<string, int> waitCycles;

    // استخدام std::priority_queue (Min-Heap) لحالات الطوارئ O(log N)
    priority_queue<EmergencyEvent, vector<EmergencyEvent>, greater<EmergencyEvent>> emergencyHeap;

    string activeLane = "East";
    int totalPassed = 0;
    int incidentsResolved = 0;
    vector<string> logs;

    ActiveScene scene;
    PendingReport pending;

    string getCurrentTime() {
        time_t now = time(0);
        tm* ltm = localtime(&now);
        char buf[16];
        sprintf(buf, "%02d:%02d:%02d", ltm->tm_hour, ltm->tm_min, ltm->tm_sec);
        return string(buf);
    }

    void addLog(const string& msg) {
        logs.insert(logs.begin(), "[" + getCurrentTime() + "] " + msg);
        if (logs.size() > 20) logs.pop_back();
    }

    void spawnVehicles() {
        vector<string> types = {"🚗", "🚙", "🚕", "🚌", "🚚"};
        vector<string> dirs = {"North", "South", "East", "West"};
        for (const string& d : dirs) {
            if (rand() % 100 < 55) {
                lanes[d].push_back(types[rand() % types.size()]);
            }
        }
    }

public:
    SmartTrafficController() {
        srand((unsigned)time(0));
        reset();
    }

    void reset() {
        lanes["North"] = {"🚗", "🚙", "🚕"};
        lanes["South"] = {"🚗", "🚌"};
        lanes["East"]  = {"🚗", "🚙", "🚗", "🚚"};
        lanes["West"]  = {"🚗", "🚕"};

        waitCycles = {{"North", 1}, {"South", 2}, {"East", 0}, {"West", 1}};
        while (!emergencyHeap.empty()) emergencyHeap.pop();

        activeLane = "East";
        totalPassed = 0;
        incidentsResolved = 0;
        scene = ActiveScene();
        pending = PendingReport();
        logs.clear();
        addLog("Horus University C++ Smart Traffic Grid Initialized.");
    }

    // تحديد الإشارة المثلى (خوارزمية منع المجاعة + فحص الأولوية القصوى)
    pair<string, bool> selectOptimalLane() {
        if (!emergencyHeap.empty()) {
            return {emergencyHeap.top().lane, true};
        }
        string bestLane = "East";
        int maxScore = -1;
        for (auto& pair : lanes) {
            string name = pair.first;
            int qSize = (int)pair.second.size();
            int score = (qSize == 0) ? -1 : (qSize * 2 + waitCycles[name]);
            if (score > maxScore) {
                maxScore = score;
                bestLane = name;
            }
        }
        return {bestLane, false};
    }

    void triggerAccident() {
        vector<string> dirs = {"North", "South", "East", "West"};
        string lane = dirs[rand() % 4];
        pending.active = true;
        pending.lane = lane;
        pending.hasFire = true;

        scene.active = true;
        scene.lane = lane;
        scene.hasFire = true;
        scene.injured = 0;
        scene.fatalities = 0;
        scene.units = {"🚓"};
        scene.timer = 0;

        emergencyHeap.push({2, (long)time(0), lane, "🚓", "Police Unit"});
        lanes[lane].push_front("🚓");
        addLog("💥 LIVE COLLISION on " + lane + " Lane! Police 🚓 securing scene.");
    }

    void confirmCasualties(const string& lane, int injured, int fatalities, bool fire) {
        vector<string> units = {"🚓"};
        if (injured > 0 || fatalities > 0) {
            emergencyHeap.push({1, (long)time(0), lane, "🚑", "Horus Ambulance"});
            lanes[lane].push_front("🚑");
            units.push_back("🚑");
            addLog("🚑 CASUALTY ALERT (" + to_string(injured) + " Injured) on " + lane + "! Horus Ambulance dispatched.");
        }
        if (fire) {
            emergencyHeap.push({1, (long)time(0), lane, "🚒", "Fire Brigade"});
            lanes[lane].push_front("🚒");
            units.push_back("🚒");
            addLog("🚒 FIRE ALERT on " + lane + "! Fire Truck spraying water cannons.");
        }
        scene.active = true;
        scene.lane = lane;
        scene.hasFire = fire;
        scene.injured = injured;
        scene.fatalities = fatalities;
        scene.units = units;
        scene.timer = 3;
        pending.active = false;
    }

    void stepCycle() {
        if (pending.active) return; // إيقاف مؤقت لحين إدخال تقرير الإصابات

        auto decision = selectOptimalLane();
        activeLane = decision.first;

        for (auto& w : waitCycles) {
            w.second = (w.first == activeLane) ? 0 : w.second + 1;
        }

        int cleared = 0;
        for (int i = 0; i < 4; ++i) {
            if (!lanes[activeLane].empty()) {
                string v = lanes[activeLane].front();
                lanes[activeLane].pop_front();
                cleared++;
                if ((v == "🚑" || v == "🚒" || v == "🚓") && !emergencyHeap.empty()) {
                    EmergencyEvent ev = emergencyHeap.top();
                    emergencyHeap.pop();
                    incidentsResolved++;
                    addLog("✅ " + ev.unitName + " " + ev.unitIcon + " cleared " + activeLane + " Lane!");
                }
            }
        }

        if (scene.active) {
            if (scene.timer > 1) {
                scene.timer--;
                if (scene.timer == 1) scene.hasFire = false; // إطفاء النار وتحولها لدخان
            } else {
                addLog("🛣️ Road cleared on " + scene.lane + " Lane! Normal traffic resumed.");
                scene = ActiveScene();
            }
        }

        totalPassed += cleared;
        spawnVehicles();
    }

    // توليد JSON بالحالة الحية للواجهة
    string getStateJSON() {
        auto decision = selectOptimalLane();
        int totalWaiting = 0;
        for (auto& p : lanes) totalWaiting += (int)p.second.size();

        stringstream ss;
        ss << "{";
        ss << "\"activeLane\":\"" << decision.first << "\",";
        ss << "\"isEmergency\":" << (decision.second || scene.active ? "true" : "false") << ",";
        ss << "\"totalWaiting\":" << totalWaiting << ",";
        ss << "\"totalPassed\":" << totalPassed << ",";
        ss << "\"incidentsResolved\":" << incidentsResolved << ",";

        // الطوابير
        ss << "\"lanes\":{";
        vector<string> dirs = {"North", "South", "East", "West"};
        for (size_t i = 0; i < dirs.size(); ++i) {
            ss << "\"" << dirs[i] << "\":[";
            for (size_t j = 0; j < lanes[dirs[i]].size(); ++j) {
                ss << "\"" << lanes[dirs[i]][j] << "\"" << (j + 1 < lanes[dirs[i]].size() ? "," : "");
            }
            ss << "]" << (i + 1 < dirs.size() ? "," : "");
        }
        ss << "},";

        // التقرير المعلق
        ss << "\"pending\":{\"active\":" << (pending.active ? "true" : "false")
           << ",\"lane\":\"" << pending.lane << "\"},";

        // المشهد الحي
        ss << "\"scene\":{\"active\":" << (scene.active ? "true" : "false")
           << ",\"lane\":\"" << scene.lane << "\""
           << ",\"hasFire\":" << (scene.hasFire ? "true" : "false")
           << ",\"injured\":" << scene.injured
           << ",\"units\":[";
        for (size_t i = 0; i < scene.units.size(); ++i) {
            ss << "\"" << scene.units[i] << "\"" << (i + 1 < scene.units.size() ? "," : "");
        }
        ss << "]},";

        // السجلات
        ss << "\"logs\":[";
        for (size_t i = 0; i < logs.size(); ++i) {
            ss << "\"" << logs[i] << "\"" << (i + 1 < logs.size() ? "," : "");
        }
        ss << "]}";
        return ss.str();
    }
};

// --- 2. واجهة الويب المدمجة (HTML/CSS/JS Frontend) ---
string getWebUI() {
    return R"HTML(
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Horus University | C++ Smart Traffic Controller</title>
<style>
    body { margin:0; font-family:'Segoe UI',sans-serif; background:#0b0f19; color:#e2e8f0; display:flex; min-height:100vh; }
    .sidebar { width:290px; background:#111827; padding:20px; border-right:1px solid #1f2937; display:flex; flex-direction:column; gap:14px; }
    .main { flex:1; padding:22px; overflow-y:auto; }
    .banner { background:linear-gradient(90deg,#1e3a8a,#0f172a,#1e3a8a); padding:10px; border-radius:10px; border:1px solid #3b82f6; text-align:center; font-weight:800; color:#93c5fd; letter-spacing:1px; margin-bottom:14px; }
    .btn { padding:11px; border:none; border-radius:8px; font-weight:bold; cursor:pointer; color:white; font-size:14px; transition:0.2s; }
    .btn-red { background:#dc2626; } .btn-red:hover { background:#b91c1c; }
    .btn-blue { background:#2563eb; } .btn-blue:hover { background:#1d4ed8; }
    .btn-gray { background:#374151; } .btn-gray:hover { background:#4b5563; }
    .metrics { display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin-bottom:16px; }
    .m-card { background:#161b22; padding:14px; border-radius:10px; border:1px solid #30363d; }
    .m-val { font-size:24px; font-weight:bold; margin-top:4px; }
    .lanes-grid { display:grid; grid-template-columns:repeat(2,1fr); gap:12px; margin-bottom:16px; }
    .lane-card { padding:14px; border-radius:12px; transition:0.3s; }
    .green { background:#064e3b; border:2px solid #10b981; }
    .red { background:#450a0a; border:2px solid #ef4444; }
    .em { background:linear-gradient(135deg,#7f1d1d,#991b1b); border:2px solid #facc15; box-shadow:0 0 18px rgba(250,204,21,0.4); }
    .v-strip { background:rgba(0,0,0,0.35); padding:8px; border-radius:8px; margin-top:8px; font-size:22px; min-height:36px; letter-spacing:3px; }
    .road { position:relative; height:210px; background:linear-gradient(180deg,#0f172a,#1e293b); border-radius:16px; border:2px solid #334155; overflow:hidden; margin-bottom:16px; }
    .asphalt { position:absolute; bottom:0; width:100%; height:130px; background:#1f2937; border-top:4px solid #64748b; }
    .divider { position:absolute; top:62px; width:200%; height:4px; background:repeating-linear-gradient(90deg,#fff 0,#fff 35px,transparent 35px,transparent 70px); animation:roadMove 2s linear infinite; opacity:0.6; }
    @keyframes roadMove { 0%{transform:translateX(0)} 100%{transform:translateX(-70px)} }
    .hud { position:absolute; top:10px; left:15px; right:15px; display:flex; justify-content:space-between; z-index:10; }
    .badge { background:rgba(15,23,42,0.9); padding:5px 14px; border-radius:20px; font-weight:bold; font-size:13px; border:1px solid #10b981; color:#10b981; }
    .car { position:absolute; font-size:36px; transform:scaleX(-1); animation:drive 5s linear infinite; }
    @keyframes drive { 0%{left:-8%} 100%{left:108%} }
    .zone { position:absolute; right:5%; bottom:20px; text-align:center; z-index:12; }
    .fire { position:absolute; top:-24px; left:15px; font-size:40px; animation:flicker 0.35s infinite alternate; }
    @keyframes flicker { from{transform:scale(0.9)} to{transform:scale(1.2)} }
    .ft-wrap { position:absolute; bottom:64px; left:65%; display:flex; align-items:center; z-index:15; }
    .ft-body { font-size:46px; transform:scaleX(-1); }
    .water { font-size:28px; margin-left:6px; animation:spray 0.3s infinite alternate; filter:drop-shadow(0 0 8px #38bdf8); }
    @keyframes spray { from{opacity:0.5;transform:translateX(0)} to{opacity:1;transform:translateX(12px)} }
    .amb { position:absolute; bottom:14px; left:72%; font-size:42px; transform:scaleX(-1); z-index:16; }
    .pol { position:absolute; bottom:70px; left:52%; font-size:38px; transform:scaleX(-1); z-index:14; }
    .alert-modal { background:#450a0a; border:2px solid #f59e0b; padding:15px; border-radius:12px; margin-bottom:15px; display:none; }
    .logs { background:#111827; border:1px solid #374151; border-radius:10px; padding:12px; font-family:monospace; font-size:12px; height:140px; overflow-y:auto; }
</style>
</head>
<body>
    <div class="sidebar">
        <h3 style="margin:0;">🎛️ C++ Control Panel</h3>
        <label><input type="checkbox" id="autoRun" checked> 🔄 Auto-Simulation (Live)</label>
        <button class="btn btn-red" onclick="api('/accident')">💥 Trigger Live Road Accident!</button>
        <button class="btn btn-blue" onclick="api('/step')">▶️ Step Forward (1 Cycle)</button>
        <hr style="border-color:#1f2937;width:100%;">
        <div style="font-size:13px; color:#93c5fd;"><b>Engine:</b> Pure C++ STL<br>• <code>std::deque</code> (O(1) Queues)<br>• <code>std::priority_queue</code> (Min-Heap)<br>• <code>Winsock2</code> HTTP Server</div>
        <button class="btn btn-gray" onclick="api('/reset')">🗑️ Reset System</button>
    </div>

    <div class="main">
        <div class="banner">🎓 HORUS UNIVERSITY — FACULTY OF ARTIFICIAL INTELLIGENCE (C++ EDITION)</div>
        <h2 style="margin:0 0 14px 0;">🚦 Smart Traffic Intersection & Live Disaster Response Grid</h2>

        <div id="alertBox" class="alert-modal">
            <b style="color:#fbbf24;">🚨 LIVE COLLISION DETECTED ON <span id="repLane"></span> LANE!</b><br><br>
            Injured Count: <input type="number" id="injIn" value="2" min="0" max="10" style="width:50px;">
            Fatalities: <input type="number" id="fatIn" value="0" min="0" max="10" style="width:50px;">
            <label><input type="checkbox" id="fireIn" checked> 🔥 Fire Outbreak</label>
            <button class="btn btn-red" style="margin-left:10px;" onclick="submitReport()">🚑 Dispatch Horus Rescue Units!</button>
        </div>

        <div class="metrics">
            <div class="m-card"><div>Vehicles in Queue</div><div class="m-val" id="mWait">0</div></div>
            <div class="m-card"><div>Vehicles Cleared</div><div class="m-val" id="mPass">0</div></div>
            <div class="m-card"><div>Emergencies Resolved</div><div class="m-val" id="mResc">0</div></div>
            <div class="m-card"><div>C++ Engine Status</div><div class="m-val" id="mStat" style="font-size:16px;padding-top:6px;">🟢 ACTIVE</div></div>
        </div>

        <div class="lanes-grid" id="lanesGrid"></div>

        <div class="road">
            <div class="hud">
                <div class="badge" id="roadBadge">🟢 LIVE TRAFFIC FLOW</div>
                <div class="badge" style="border-color:#3b82f6;color:#93c5fd;">⚙️ C++ STL REAL-TIME ENGINE</div>
            </div>
            <div class="asphalt">
                <div class="divider"></div>
                <div id="roadScene"></div>
            </div>
        </div>

        <div class="logs" id="logBox"></div>
    </div>

<script>
async function api(path) {
    const res = await fetch(path);
    const data = await res.json();
    render(data);
}

function submitReport() {
    const inj = document.getElementById('injIn').value;
    const fat = document.getElementById('fatIn').value;
    const fire = document.getElementById('fireIn').checked ? 1 : 0;
    api(`/confirm?inj=${inj}&fat=${fat}&fire=${fire}`);
}

function render(d) {
    document.getElementById('mWait').innerText = d.totalWaiting + ' 🚗';
    document.getElementById('mPass').innerText = d.totalPassed + ' ✅';
    document.getElementById('mResc').innerText = d.incidentsResolved + ' 🛡️';
    document.getElementById('mStat').innerText = d.isEmergency ? '🚨 DISASTER RESPONSE' : '🟢 AI ADAPTIVE FLOW';

    const alertBox = document.getElementById('alertBox');
    if (d.pending.active) {
        alertBox.style.display = 'block';
        document.getElementById('repLane').innerText = d.pending.lane.toUpperCase();
    } else {
        alertBox.style.display = 'none';
    }

    let lanesHtml = '';
    for (const [name, q] of Object.entries(d.lanes)) {
        const hasUnit = q.some(x => ['🚑','🚒','🚓'].includes(x));
        const isGreen = (name === d.activeLane);
        const cls = hasUnit ? 'em' : (isGreen ? 'green' : 'red');
        const txt = hasUnit ? '🚨 PRIORITY OPEN' : (isGreen ? '🟢 GREEN (FLOW)' : '🔴 RED (WAIT)');
        lanesHtml += `<div class="lane-card ${cls}">
            <div style="display:flex;justify-content:space-between;font-weight:bold;"><span>🧭 ${name} Lane</span><span>${txt}</span></div>
            <div class="v-strip">${q.length ? q.join('') : '<span style="font-size:13px;opacity:0.7;">Clear</span>'}</div>
        </div>`;
    }
    document.getElementById('lanesGrid').innerHTML = lanesHtml;

    const badge = document.getElementById('roadBadge');
    const sceneDiv = document.getElementById('roadScene');
    if (d.scene.active) {
        badge.style.color = '#facc15'; badge.style.borderColor = '#facc15';
        badge.innerText = `🚨 INCIDENT ON ${d.scene.lane.toUpperCase()} — UNITS: ${d.scene.units.join(' ')}`;
        let html = `<div class="zone"><div style="font-size:38px;">🚗💥🚙</div>
            ${d.scene.hasFire ? '<div class="fire">🔥</div>' : '<div class="fire">💨</div>'}
            ${d.scene.injured > 0 ? '<div style="position:absolute;bottom:0;left:-25px;font-size:30px;">🤕</div>' : ''}
            <div style="background:#dc2626;font-size:10px;padding:2px 6px;border-radius:4px;">ACCIDENT (${d.scene.lane})</div></div>`;
        if (d.scene.units.includes('🚒')) {
            html += `<div class="ft-wrap"><div class="ft-body">🚒</div>${d.scene.hasFire ? '<div class="water">💦💦💦</div>' : ''}</div>`;
        }
        if (d.scene.units.includes('🚑')) html += `<div class="amb">🚑</div>`;
        if (d.scene.units.includes('🚓')) html += `<div class="pol">🚓</div>`;
        sceneDiv.innerHTML = html;
    } else {
        badge.style.color = '#10b981'; badge.style.borderColor = '#10b981';
        badge.innerText = `🟢 GREEN CORRIDOR: ${d.activeLane.toUpperCase()} LANE`;
        sceneDiv.innerHTML = `<div class="car" style="bottom:70px;">🚗</div><div class="car" style="bottom:16px;animation-delay:1.5s;">🚙</div><div class="car" style="bottom:70px;animation-delay:3s;">🚕</div>`;
    }

    document.getElementById('logBox').innerHTML = d.logs.join('<br>');
}

setInterval(() => {
    if (document.getElementById('autoRun').checked) api('/step');
    else api('/state');
}, 2200);

api('/state');
</script>
</body>
</html>
)HTML";
}

// --- 3. السيرفر المدمج في C++ ---
int main() {
#ifdef _WIN32
    WSADATA wsaData;
    WSAStartup(MAKEWORD(2, 2), &wsaData);
#endif

    SmartTrafficController controller;
    int server_fd = socket(AF_INET, SOCK_STREAM, 0);
    int opt = 1;
    setsockopt(server_fd, SOL_SOCKET, SO_REUSEADDR, (char*)&opt, sizeof(opt));

    sockaddr_in address{};
    address.sin_family = AF_INET;
    address.sin_addr.s_addr = INADDR_ANY;
    address.sin_port = htons(8080);

    bind(server_fd, (struct sockaddr*)&address, sizeof(address));
    listen(server_fd, 10);

    cout << "==========================================================" << endl;
    cout << "  HORUS UNIVERSITY - C++ SMART TRAFFIC CONTROLLER RUNNING " << endl;
    cout << "  Open in your browser: http://localhost:8080             " << endl;
    cout << "==========================================================" << endl;

    while (true) {
        sockaddr_in client_addr{};
        socklen_t addrlen = sizeof(client_addr);
        int client_socket = accept(server_fd, (struct sockaddr*)&client_addr, &addrlen);
        if (client_socket < 0) continue;

        char buffer[4096] = {0};
        recv(client_socket, buffer, 4096, 0);
        string request(buffer);

        string contentType = "application/json";
        string body = "";

        if (request.find("GET / ") != string::npos) {
            contentType = "text/html; charset=UTF-8";
            body = getWebUI();
        } else if (request.find("GET /step") != string::npos) {
            controller.stepCycle();
            body = controller.getStateJSON();
        } else if (request.find("GET /accident") != string::npos) {
            controller.triggerAccident();
            body = controller.getStateJSON();
        } else if (request.find("GET /confirm") != string::npos) {
            int inj = 2, fat = 0, fire = 1;
            size_t p1 = request.find("inj=");
            size_t p2 = request.find("fat=");
            size_t p3 = request.find("fire=");
            if (p1 != string::npos) inj = stoi(request.substr(p1 + 4));
            if (p2 != string::npos) fat = stoi(request.substr(p2 + 4));
            if (p3 != string::npos) fire = stoi(request.substr(p3 + 5));
            // تأكيد الحادث على المسار المعلق
            controller.confirmCasualties("North", inj, fat, fire == 1);
            body = controller.getStateJSON();
        } else if (request.find("GET /reset") != string::npos) {
            controller.reset();
            body = controller.getStateJSON();
        } else {
            body = controller.getStateJSON();
        }

        string response = "HTTP/1.1 200 OK\r\nContent-Type: " + contentType +
                          "\r\nContent-Length: " + to_string(body.size()) +
                          "\r\nConnection: close\r\n\r\n" + body;

        send(client_socket, response.c_str(), (int)response.size(), 0);
#ifdef _WIN32
        closesocket(client_socket);
#else
        close(client_socket);
#endif
    }
    return 0;
}
