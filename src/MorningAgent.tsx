import { useEffect, useRef, useState } from "react";
import { morningAPI, type AgentReply, type OrderPlan } from "./morning-api";
import "./morning-agent.css";

// The alarm is a WEB SIMULATION, not an integration with the phone's native alarm.
// The time displayed on the alarm screen is exactly what is sent to the agent.
const koreaTime = () => new Intl.DateTimeFormat("en-GB", {
  timeZone: "Asia/Seoul", hour: "2-digit", minute: "2-digit", hour12: false,
}).format(new Date());
const demoDate = () => {
  const parts = new Intl.DateTimeFormat("en-US", { timeZone: "Asia/Seoul", year: "numeric", month: "2-digit", day: "2-digit" }).formatToParts(new Date());
  const get = (name: string) => parts.find(part => part.type === name)?.value ?? "";
  return `${get("year")}-${get("month")}-${get("day")}`;
};
const showTime = (v?: string | null) => {
  if (!v) return "—";
  const parsed = new Date(v);
  return Number.isNaN(parsed.getTime()) ? v : parsed.toLocaleTimeString("ko-KR", { hour: "2-digit", minute: "2-digit", hour12: false, timeZone: "Asia/Seoul" });
};
const validHHMM = (value: string) => /^([01]\d|2[0-3]):[0-5]\d$/.test(value);
const classify = (time: string) => time >= "07:55" ? "매우 촉박" : time >= "07:40" ? "늦잠" : "정상 기상";

type Screen = "alarm" | "agent" | "original";
export default function MorningAgent({ onOriginalChange }: { onOriginalChange?: (show: boolean) => void }) {
  const [screen, setScreen] = useState<Screen>("alarm");
  const [clockMode, setClockMode] = useState<"demo" | "real">("demo");
  const [demoClock, setDemoClock] = useState("07:10");
  const [realClock, setRealClock] = useState(koreaTime);
  const [wokeAt, setWokeAt] = useState<string | null>(null);
  const [reply, setReply] = useState<AgentReply | null>(null);
  const [order, setOrder] = useState<OrderPlan | null>(null);
  const [input, setInput] = useState("");
  const [working, setWorking] = useState(false);
  const [error, setError] = useState("");
  const [changeBanner, setChangeBanner] = useState("");
  const [autoPending, setAutoPending] = useState(false);
  const orderRef = useRef<OrderPlan | null>(null);
  const workingRef = useRef(false);
  const autoTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const displayTime = clockMode === "real" ? realClock : demoClock;
  useEffect(() => {
    const timer = setInterval(() => setRealClock(koreaTime()), 1000);
    return () => clearInterval(timer);
  }, []);
  useEffect(() => { orderRef.current = order; }, [order]);
  useEffect(() => () => { if (autoTimer.current) clearTimeout(autoTimer.current); }, []);
  useEffect(() => { onOriginalChange?.(screen === "original"); }, [screen, onOriginalChange]);

  function applyReply(next: AgentReply) {
    setReply(next);
    if (next.order) {
      const previous = orderRef.current;
      if (previous?.order_id && previous.order_id === next.order.order_id && previous.pickup_at !== next.order.pickup_at) {
        setChangeBanner(`픽업 예상시간이 ${showTime(previous.pickup_at)} → ${showTime(next.order.pickup_at)}로 바뀌었어요.`);
      }
      setOrder(next.order);
      orderRef.current = next.order;
    }
  }
  async function run(task: () => Promise<AgentReply>) {
    if (workingRef.current) return;
    workingRef.current = true;
    setWorking(true);
    setError("");
    try { applyReply(await task()); }
    catch (e) { setError(e instanceof Error ? e.message : "서버 연결에 실패했어요."); }
    finally { workingRef.current = false; setWorking(false); }
  }
  function alarmOff() {
    if (!validHHMM(displayTime)) { setError("알람 시각을 HH:MM으로 입력해 주세요."); return; }
    if (autoTimer.current) clearTimeout(autoTimer.current);
    setAutoPending(false); setReply(null); setOrder(null); orderRef.current = null;
    setChangeBanner(""); setInput(""); setWokeAt(displayTime);
    setScreen("agent");
    // The SAME HH:MM displayed on the alarm is sent; backend determines normal/late/tight.
    void run(() => morningAPI.start("u1", demoDate(), displayTime));
  }
  function choose(answer: string) {
    if (!reply) return;
    const text = input.trim() || undefined;
    setInput("");
    void run(() => morningAPI.resume(reply.thread_id, answer, text));
  }
  function reset() {
    if (autoTimer.current) clearTimeout(autoTimer.current);
    setAutoPending(false); setWokeAt(null); setReply(null); setOrder(null);
    orderRef.current = null; setError(""); setChangeBanner(""); setScreen("alarm");
  }
  function delayDemo() {
    const id = orderRef.current?.order_id;
    if (id) void run(() => morningAPI.delay(id, "[5호선] 차량 고장으로 열차가 약 15분 지연 운행 중입니다"));
  }
  function autoDelayDemo() {
    const id = orderRef.current?.order_id;
    if (!id || autoPending || workingRef.current) return;
    setAutoPending(true);
    autoTimer.current = setTimeout(() => {
      setAutoPending(false);
      void run(() => morningAPI.delay(id, "[5호선] 차량 고장으로 열차가 약 15분 지연 운행 중입니다"));
    }, 4000);
  }
  useEffect(() => {
    const id = reply?.order?.order_id;
    if (!id || screen !== "agent") return;
    let active = true;
    const timer = setInterval(async () => {
      try {
        const updated = await morningAPI.getOrder(id);
        if (!active) return;
        const before = orderRef.current;
        if (before && before.pickup_at !== updated.pickup_at) {
          setChangeBanner(`픽업 예상시간이 ${showTime(before.pickup_at)} → ${showTime(updated.pickup_at)}로 바뀌었어요.`);
        }
        orderRef.current = updated;
        setOrder(updated);
      } catch { /* keep last known state while temporarily disconnected */ }
    }, 5000);
    return () => { active = false; clearInterval(timer); };
  }, [reply?.order?.order_id, screen]);

  if (screen === "original") {
    return <button className="ma-return" onClick={reset}>⏰ 알람 데모 다시 시작</button>;
  }

  const plan = order || reply?.order;
  return <main className="ma-fullscreen">
    <div className="ma-device">
      {screen === "alarm" ? <>
        <div className="ma-status"><span>모닝모닝 · 알람 시뮬레이션</span><span>●●● ◕</span></div>
        <div className="ma-alarm-center">
          <div className="ma-sun">☀</div>
          <div className="ma-kicker">좋은 아침이에요</div>
          <h1 className="ma-clock" aria-label={`알람 ${displayTime}`}>{displayTime}</h1>
          <p className="ma-alarm-label">아침 알람이 울리고 있어요</p>
          <span className="ma-classification">{classify(displayTime)} · 08:10 출발 예정</span>
        </div>
        <div className="ma-alarm-footer">
          <button className="ma-dismiss" onClick={alarmOff} disabled={working}>알람 끄기 <span>→</span></button>
          <p>알람을 끄면 현재 표시된 시각으로 자동 분석하고 메뉴를 추천해요.</p>
          <div className="ma-demo-tools">
            <div className="ma-demo-heading">시연 시간 설정 <small>(실제 폰 알람 연동 아님)</small></div>
            <div className="ma-time-modes">
              <button className={clockMode === "demo" ? "selected" : ""} onClick={() => setClockMode("demo")}>가상 아침</button>
              <button className={clockMode === "real" ? "selected" : ""} onClick={() => setClockMode("real")}>현재 실제 시각</button>
            </div>
            {clockMode === "demo" && <div className="ma-preset-row">
              <button onClick={() => setDemoClock("07:10")}>07:10 정상</button>
              <button onClick={() => setDemoClock("07:48")}>07:48 늦잠</button>
              <button onClick={() => setDemoClock("07:55")}>07:55 촉박</button>
              <input aria-label="가상 알람 시각" type="time" value={demoClock} onChange={e => setDemoClock(e.target.value)} />
            </div>}
          </div>
          {error && <p role="alert" className="ma-error">{error}</p>}
          <button className="ma-original-link" onClick={() => setScreen("original")}>기존 Figma 화면 보기</button>
        </div>
      </> : <>
        <div className="ma-agent-top"><span>☀ MORNING MORNING</span><button onClick={reset}>처음부터 ↺</button></div>
        <div className="ma-agent-body">
          <div className="ma-greeting">좋은 아침이에요!</div>
          <h1>{reply?.step === "ordered" ? "주문이 접수됐어요" : reply?.step === "replanned" ? "픽업 시간을 다시 계산했어요" : reply?.step === "skipped" ? "오늘은 건너뛸게요" : "오늘 아침을 준비해 볼까요?"}</h1>
          <p className="ma-intro">{wokeAt}에 알람을 해제했어요 · {wokeAt ? classify(wokeAt) : "분석 중"}</p>
          <div className="ma-schedule"><div><small>기상</small><strong>{wokeAt || "—"}</strong></div><div><small>예정 출발</small><strong>08:10</strong></div><div><small>첫 일정</small><strong>{wokeAt && wokeAt >= "07:55" ? "08:55" : "09:00"}</strong></div></div>
          {working && <div className="ma-loading" role="status">☀ 일정과 매장 대기시간을 계산하고 있어요…</div>}
          {error && <div className="ma-error" role="alert">{error}<small>FastAPI 서버(8000)가 실행 중인지 확인해 주세요.</small><button onClick={reset}>알람 화면으로 돌아가기</button></div>}
          {reply && <div className="ma-card">
            <span className="ma-tag">{reply.step === "ordered" ? "✓ 주문 접수" : reply.step === "replanned" ? "↻ 일정 재계산" : reply.step === "skipped" ? "주문 없음" : "☀ 아침 안내"}</span>
            {plan && reply.step !== "skipped" && <><h2>{plan.menu_name}</h2><div className="ma-store">{plan.store_name} · {plan.price_krw.toLocaleString("ko-KR")}원</div></>}
            <p className="ma-message">{reply.message}</p>
            {reply.reason && <p className="ma-reason">{reply.reason}</p>}
            {plan && reply.step !== "skipped" && <>
              <div className="ma-metrics"><div><small>매장 도착</small><strong>{showTime(plan.arrival_at)}</strong></div><div><small>음식 준비 완료</small><strong>{showTime(plan.ready_at)}</strong></div><div><small>픽업 예정</small><strong>{showTime(plan.pickup_at)}</strong></div><div><small>예상 대기·제조</small><strong>{plan.wait_min}분</strong></div></div>
              <div className="ma-safe">{plan.safety_margin_min >= 0 ? `✓ 일정 기준 안전 여유 ${plan.safety_margin_min}분` : `⚠ 지각 위험 ${Math.abs(plan.safety_margin_min)}분 · 주문 변경은 매장에 확정되지 않았어요`}</div>
              {plan.order_id && <div className="ma-order-meta">주문번호 {plan.order_id} · {plan.status} · 5초마다 자동 조회</div>}
            </>}
            {reply.step === "ask_followup" && <input className="ma-free-input" value={input} onChange={e => setInput(e.target.value)} placeholder="예: 따뜻하고 든든한 메뉴" />}
            {reply.options.length > 0 && <div className="ma-action-stack">{reply.options.map((option,i) => <button key={`${option}-${i}`} disabled={working} className={i === 0 ? "ma-action-primary" : "ma-action-secondary"} onClick={() => choose(option)}>{option}</button>)}</div>}
            {reply.step === "error" && <button className="ma-action-secondary" onClick={reset}>다시 시도</button>}
          </div>}
          {reply?.step === "ask_breakfast" && <p className="ma-intro">※ 현재 에이전트 계약은 '평소대로'를 선택하면 바로 가상 주문합니다. 주문 전에 메뉴 확인을 받는 흐름은 에이전트 수정이 필요해요.</p>}
          {changeBanner && <div className="ma-change-banner" role="status">↻ {changeBanner}</div>}
          {plan?.order_id && (reply?.step === "ordered" || reply?.step === "replanned") && <div className="ma-delay-box"><h3>🚇 교통 지연 데모</h3><p>실제 교통 API가 아닌 가상 이벤트입니다.</p><div className="ma-delay-actions"><button disabled={working} onClick={delayDemo}>15분 지연 발생</button><button disabled={working || autoPending} onClick={autoDelayDemo}>{autoPending ? "4초 후 자동 발생…" : "4초 후 자동 지연"}</button></div></div>}
          <div className="ma-disclaimer">추천·대기·주문은 가상 환경 기준입니다. 매장·교통 실시간 정보 또는 실제 결제·알람 연동은 아닙니다.</div>
          <button className="ma-original-link" onClick={() => setScreen("original")}>기존 Figma 화면 보기</button>
        </div>
      </>}
    </div>
  </main>;
}
