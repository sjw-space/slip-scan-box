// 전표 박스 모터 시험 프로그램 (카메라 없이 모터 2개, 버튼, 조명만 씁니다)
// 전원: 모터는 5V 어댑터, 보드는 PC USB. 어댑터의 5V를 보드 5V 핀에 연결하지 말고 GND만 서로 잇습니다.
// 시리얼 모니터에 ? 를 치면 명령 목록이 나옵니다.
#include <Arduino.h>
#include <Preferences.h>

constexpr uint8_t BUTTON = 38, LIGHT = 2;
constexpr float STEPS_PER_DEG = 4096 / 360.0f;            // half steps of a 28BYJ-48
constexpr int SLOW = 3000, FAST = 1400, HOMING = 2000;    // microseconds per half step: start, travel, towards the stop
constexpr int RAMP = 20;                                  // how much faster each half step gets
constexpr int LAND_MS = 1000, SLIDE_MS = 800, LIGHT_MS = 1200, REST_MS = 30000;
constexpr float EXTRA = 20;                               // degrees turned beyond the stop, more than a landing slip can push the arm

struct Settings {
  float start = 5;                      // snail plate: degrees from its stop to "시작"
  float photo[3] = {3.1, 36.9, 71.9};   // arm: degrees below the upper end of the slits
  float hide = 90.4;
  int8_t dir[2] = {1, 1};
} cfg;
Preferences prefs;
bool halted = false, resting = true;
uint32_t lastMove = 0;
unsigned slips = 0;

// both USB-C ports of the board work: Serial is OTG, Serial0 is TTL
void say(const char *format, ...) {
  char text[800];
  va_list list;
  va_start(list, format);
  vsnprintf(text, sizeof text, format, list);
  va_end(list);
  Serial0.println(text);
  if (Serial.isPlugged()) Serial.println(text);
}
int readKey() { return Serial.available() ? Serial.read() : Serial0.available() ? Serial0.read() : -1; }
bool stopAsked() {
  const int key = readKey();
  if (key == 'x' || key == 'X' || !digitalRead(BUTTON)) halted = true;
  return halted;
}
bool pause(uint32_t ms) {
  for (uint32_t from = millis(); millis() - from < ms; delay(5)) if (stopAsked()) return false;
  return true;
}

struct Motor {
  uint8_t pin[4];
  const char *name;
  int8_t &dir;
  long pos = 0;          // half steps from the stop; motor 1 counts up, the arm counts down
  uint8_t phase = 0;
  bool known = false;    // pos is measured from the stop

  void coils(uint8_t bits) { for (int i = 0; i < 4; ++i) digitalWrite(pin[i], bits >> i & 1); }
  void hold() {
    static const uint8_t table[8] = {1, 3, 2, 6, 4, 12, 8, 9};
    coils(table[phase]);
  }
  void step(int sign) {
    pos += sign;
    phase = (phase + sign * dir) & 7;
    hold();
  }
  bool turn(long steps, int fast) {
    if (halted) return false;
    const int sign = steps < 0 ? -1 : 1;
    const long count = labs(steps);
    hold();
    delay(5);
    resting = false;
    for (long i = 0; i < count; ++i) {
      if (stopAsked()) return false;
      step(sign);
      delayMicroseconds(max<long>(fast, SLOW - RAMP * min(i, count - 1 - i)));
    }
    lastMove = millis();
    return true;
  }
  bool to(float deg) { return turn(lround(deg * STEPS_PER_DEG) - pos, FAST); }
  // Turn until the stop holds the motor, then count from there. The last coil pattern is always the same, so the rest position is too.
  bool home(float deg, int sign) {
    known = false;
    if (!turn(sign * lround(deg * STEPS_PER_DEG), HOMING)) return false;
    while (phase) { step(sign); delayMicroseconds(HOMING); }
    delay(100);
    pos = 0;
    return known = true;
  }
  float angle() const { return pos / STEPS_PER_DEG; }
};
Motor plate{{42, 41, 40, 39}, "모터 1(달팽이 판)", cfg.dir[0]};
Motor arm{{47, 21, 14, 1}, "모터 2(사진 팔)", cfg.dir[1]};

void rest() { plate.coils(0); arm.coils(0); resting = true; }
bool armTo(float below) { return arm.to(-below); }
bool plateTo(int step) { return plate.to(cfg.start + 60 * step); }
bool homeArm(float deg = 130) { return arm.home(deg, 1) && armTo(cfg.photo[0]); }
bool homePlate(float deg = 330) { return plate.home(deg, -1) && plateTo(0); }
bool homeAll() {
  say("기준을 잡습니다. 걸림턱에 닿아 딱딱 소리가 나도 정상입니다.");
  return homeArm() && homePlate();
}

bool shot(int n) {
  say("  %d번 사진 자리", n);
  digitalWrite(LIGHT, HIGH);
  const bool ok = pause(LIGHT_MS);
  digitalWrite(LIGHT, LOW);
  return ok;
}
// a slip lies on the arm: find the stop again, stop at the three heights, let it slide off, come back
bool handleSlip() {
  if (!homeArm(cfg.photo[0] + EXTRA)) return false;
  for (int i = 0; i < 3; ++i) if (!armTo(cfg.photo[i]) || !shot(i + 1)) return false;
  if (!armTo(cfg.hide) || !pause(SLIDE_MS) || !armTo(cfg.photo[0])) return false;
  say("%u번째 전표 끝", ++slips);
  return true;
}
bool armReady() {
  if (!arm.known) say("먼저 h2 로 팔의 기준을 잡으세요.");
  return arm.known;
}
bool plateReady() {
  if (!plate.known) say("먼저 h1 로 달팽이 판의 기준을 잡으세요.");
  return plate.known;
}
bool runAll() {
  if (!armReady() || !plateReady()) return true;
  if (labs(plate.pos - lround(cfg.start * STEPS_PER_DEG)) > 5) { say("달팽이 판이 시작 자리가 아닙니다. h1 을 먼저 하세요."); return true; }
  if (!armTo(cfg.photo[0])) return false;
  for (int i = 1; i <= 4; ++i) {
    say("%d장째 내립니다.", i);
    if (!plateTo(i) || !pause(LAND_MS) || !handleSlip()) return false;
  }
  return homePlate(cfg.start + 240 + EXTRA);
}
bool repeatArm() {
  if (!armReady()) return true;
  for (int i = 1; i <= 20; ++i) {
    say("팔 %d / 20", i);
    if (!armTo(cfg.photo[2]) || !armTo(cfg.hide) || !homeArm(cfg.hide + EXTRA)) return false;
  }
  if (!armTo(cfg.photo[1])) return false;
  say("팔이 2번 선에 그대로 있는지 보세요.");
  return true;
}
bool repeatPlate() {
  if (!plateReady()) return true;
  for (int i = 1; i <= 5; ++i) {
    say("판 %d / 5", i);
    for (int k = 1; k <= 4; ++k) if (!plateTo(k) || !pause(200)) return false;
    if (!homePlate(cfg.start + 240 + EXTRA)) return false;
  }
  say("\"시작\" 표시가 그대로 앞을 보는지 확인하세요.");
  return true;
}

void help() {
  say("\n전표 박스 모터 시험. 움직이는 중에 x 나 버튼을 누르면 멈춥니다.\n"
      " 1+ 1-    모터 1을 10도 (+ = 위에서 볼 때 시계 방향). 1+30 처럼 각도를 붙여도 됩니다\n"
      " 2+ 2-    모터 2를 5도 (+ = 팔이 위로)");
  say(" r1 r2    그 모터가 반대로 돌 때 방향 뒤집기\n"
      " h1 h2 h  기준 잡기 (판, 팔, 둘 다)");
  say(" p1 p2 p3 팔을 사진 높이로     p0  팔 숨기기     n  판을 한 칸 (한 장 내리기)\n"
      " s1 s2 s3 지금 팔 위치를 그 사진 높이로 저장     s0  지금 판 위치를 \"시작\"으로 저장");
  say(" a        팔 위의 전표 한 장 처리 (버튼과 같음)   g  4장 전부\n"
      " t1 t2    판 5바퀴, 팔 20번 되풀이               l  조명 켜고 끄기\n"
      " i        지금 값 보기                          d  각도를 처음 값으로");
}
void info() {
  say("판: %s %.1f도, 시작 = 걸림 조각에서 %.1f도, 방향 %d", plate.known ? "기준 잡음," : "기준 없음,", plate.angle(), cfg.start, cfg.dir[0]);
  say("팔: %s 틈 위 끝에서 %.1f도 아래, 방향 %d", arm.known ? "기준 잡음," : "기준 없음,", -arm.angle(), cfg.dir[1]);
  say("사진 높이 %.1f / %.1f / %.1f도, 숨는 자리 %.1f도", cfg.photo[0], cfg.photo[1], cfg.photo[2], cfg.hide);
}
void save() { prefs.putBytes("cfg", &cfg, sizeof cfg); }

// turn by hand-typed angles; once the stop is known the motor is not driven past it
bool jog(Motor &m, const String &line, float usual, float low, float high) {
  if (line[1] != '+' && line[1] != '-') { help(); return true; }
  float deg = line.length() > 2 ? line.substring(2).toFloat() : usual;
  deg = constrain(deg, 0.0f, 90.0f) * (line[1] == '-' ? -1 : 1);
  if (m.known) deg = constrain(m.angle() + deg, low, high) - m.angle();
  const bool ok = m.turn(lround(deg * STEPS_PER_DEG), FAST);
  if (m.known) say("%s: 기준에서 %.1f도", m.name, fabs(m.angle())); else say("%s: %.1f도 돌렸습니다.", m.name, deg);
  return ok;
}
void store(int n) {
  if (n == 0) { if (!plateReady()) return; cfg.start = plate.angle(); }
  else {
    if (!armReady()) return;
    const float below = -arm.angle();
    if ((n > 1 && below <= cfg.photo[n - 2]) || (n < 3 && below >= cfg.photo[n]) || (n == 3 && below >= cfg.hide)) {
      say("1번, 2번, 3번, 숨는 자리 순서로 아래에 있어야 합니다. 저장하지 않았습니다."); return;
    }
    cfg.photo[n - 1] = below;
  }
  save();
  say("저장했습니다.");
  info();
}
void run(String line) {
  line.trim();
  line.toLowerCase();
  if (!line.length() || line == "x") return;
  while (!digitalRead(BUTTON)) delay(5);
  delay(30);
  halted = false;
  const char c = line[0];
  const int n = line.length() > 1 ? line[1] - '0' : -1;
  bool ok = true;
  if (c == '1') ok = jog(plate, line, 10, 0, 300);
  else if (c == '2') ok = jog(arm, line, 5, -110, 0);
  else if (c == 'r' && (n == 1 || n == 2)) {
    cfg.dir[n - 1] *= -1;
    (n == 1 ? plate : arm).known = false;
    save();
    say("모터 %d 방향을 뒤집었습니다. 기준은 다시 잡아야 합니다.", n);
  } else if (line == "h") ok = homeAll();
  else if (line == "h1") ok = homePlate();
  else if (line == "h2") ok = homeArm();
  else if (c == 'p' && n >= 0 && n <= 3) ok = !armReady() || armTo(n ? cfg.photo[n - 1] : cfg.hide);
  else if (c == 's' && n >= 0 && n <= 3) store(n);
  else if (c == 'n') {
    if (plateReady()) {
      const int next = lround((plate.angle() - cfg.start) / 60) + 1;
      if (next > 4) say("4장을 다 내렸습니다. h1 로 시작 자리로 돌리세요.");
      else { ok = plateTo(next); if (ok) say("%d장째 자리", next); }
    }
  } else if (c == 'a') ok = !armReady() || handleSlip();
  else if (c == 'g') ok = runAll();
  else if (line == "t1") ok = repeatPlate();
  else if (line == "t2") ok = repeatArm();
  else if (c == 'l') digitalWrite(LIGHT, !digitalRead(LIGHT));
  else if (c == 'i') info();
  else if (c == 'd') {
    const int8_t one = cfg.dir[0], two = cfg.dir[1];      // the directions belong to the wiring and stay
    cfg = Settings();
    cfg.dir[0] = one;
    cfg.dir[1] = two;
    save();
    say("각도를 처음 값으로 되돌렸습니다. 모터 방향은 그대로입니다.");
  }
  else help();
  if (!ok) { digitalWrite(LIGHT, LOW); say("멈췄습니다."); }
  while (!digitalRead(BUTTON)) delay(5);
}

void setup() {
  for (Motor *m : {&plate, &arm}) for (uint8_t p : m->pin) { pinMode(p, OUTPUT); digitalWrite(p, LOW); }
  pinMode(LIGHT, OUTPUT);
  digitalWrite(LIGHT, LOW);
  pinMode(BUTTON, INPUT_PULLUP);
  Serial0.begin(115200);
  Serial.begin(115200);
  Serial.setTxTimeoutMs(20);
  prefs.begin("motortest", false);
  if (prefs.getBytesLength("cfg") == sizeof cfg) prefs.getBytes("cfg", &cfg, sizeof cfg);
  delay(1500);
  help();
  say("처음이면 1+ 와 2+ 로 도는 방향부터 확인하세요.");
}

void loop() {
  static String line;
  for (int key; (key = readKey()) >= 0;) {
    if (key == '\n' || key == '\r') { const String full = line; line = ""; run(full); }
    else if (line.length() < 20) line += char(key);
  }
  if (!digitalRead(BUTTON)) { delay(30); if (!digitalRead(BUTTON)) run("a"); }
  if (!resting && millis() - lastMove > REST_MS) rest();     // the coils get warm when they stay on
  delay(5);
}
