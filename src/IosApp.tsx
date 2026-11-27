import { useEffect, useRef, useState } from "react";
import { Icon, meals } from "./App";

type Meal = (typeof meals)[number];
type MobileOrder = { id: string; meal: Meal; time: string; drink: string; picked: boolean };
const tabs = [
  { label: "오늘", icon: "home" },
  { label: "내 출근길", icon: "route" },
  { label: "루틴", icon: "calendar" },
  { label: "리워드", icon: "gift" },
  { label: "마이", icon: "bag" },
] as const;
const weekdays = ["월", "화", "수", "목", "금"];
const won = (n: number) => n.toLocaleString("ko-KR");

export default function IosApp() {
  const [tab, setTab] = useState(0);
  const [sheet, setSheet] = useState<"order" | "route" | "notice" | null>(null);
  const [meal, setMeal] = useState(meals[0]);
  const [time, setTime] = useState("08:40");
  const [drink, setDrink] = useState("아이스 아메리카노");
  const [orders, setOrders] = useState<MobileOrder[]>([]);
  const [days, setDays] = useState([0, 2, 4]);
  const [dayMeals, setDayMeals] = useState([0, 1, 0, 1, 2]);
  const [editingDay, setEditingDay] = useState(2);
  const [start, setStart] = useState("여의도역 3번 출구");
  const [end, setEnd] = useState("원센티널 오피스");
  const [filter, setFilter] = useState("전체");
  const [search, setSearch] = useState("");
  const [favorites, setFavorites] = useState<number[]>([]);
  const [claimed, setClaimed] = useState(false);
  const [toast, setToast] = useState("");
  const dialogRef = useRef<HTMLDialogElement>(null);
  const scrollRef = useRef<HTMLDivElement>(null);
  const activeOrder = orders.find((o) => !o.picked);
  const stamps = Math.min(3, 2 + orders.filter((o) => o.picked).length);
  useEffect(() => {
    scrollRef.current?.scrollTo(0, 0);
  }, [tab]);
  useEffect(() => {
    if (sheet) dialogRef.current?.showModal();
    else dialogRef.current?.close();
  }, [sheet]);
  useEffect(() => {
    if (toast) {
      const timer = setTimeout(() => setToast(""), 3000);
      return () => clearTimeout(timer);
    }
  }, [toast]);
  function openOrder(selected: Meal) {
    setMeal(selected);
    setSheet("order");
  }
  function orderMeal() {
    if (activeOrder) {
      setSheet(null);
      setTab(4);
      return;
    }
    setOrders((old) => [{ id: `M${old.length + 128}`, meal, time, drink, picked: false }, ...old]);
    setSheet(null);
    setTab(0);
    setToast("아침 주문 완료! 매장에서 준비할게요.");
  }
  function pickup(id: string) {
    setOrders((old) => old.map((o) => (o.id === id ? { ...o, picked: true } : o)));
    setToast("픽업 완료! 모닝 스탬프가 적립됐어요.");
  }
  function toggleFavorite(id: number) {
    setFavorites((old) => (old.includes(id) ? old.filter((i) => i !== id) : [...old, id]));
  }
  const filteredMeals = meals.filter(
    (m) =>
      (filter === "전체" ||
        filter === m.category ||
        (filter === "찜한 메뉴" && favorites.includes(m.id))) &&
      `${m.name} ${m.shop}`.includes(search),
  );

  return (
    <div className="ios-studio">
      <header className="ios-studio-header">
        <span>
          <Icon name="sun" size={27} />
          <b>모닝모닝</b>
          <i>iOS EXPERIENCE</i>
        </span>
        <span className="ios-build-label">
          <span /> INTERACTIVE PROTOTYPE · v1.0
        </span>
      </header>
      <div className="ios-studio-content">
        <aside className="ios-editorial">
          <span className="ios-editorial-label">GOOD MORNING, ON THE GO.</span>
          <h1>
            가벼운 터치,
            <br />
            든든한 시작.
          </h1>
          <p>
            늘 걷던 출근길에
            <br />
            나를 위한 아침 하나를 더해요.
          </p>
          <div className="ios-editorial-line" />
          <div className="ios-feature">
            <span>01</span>
            <div>
              <b>가는 길에, 기다림 없이</b>
              <p>내 출근 동선에 맞춘 원탭 픽업</p>
            </div>
          </div>
          <div className="ios-feature">
            <span>02</span>
            <div>
              <b>내 취향대로, 나의 리듬대로</b>
              <p>고민 없이 챙기는 주간 아침 루틴</p>
            </div>
          </div>
          <div className="ios-feature">
            <span>03</span>
            <div>
              <b>작은 습관에, 기분 좋은 선물</b>
              <p>차곡차곡 쌓이는 모닝 리워드</p>
            </div>
          </div>
          <span className="ios-editorial-foot">Designed for your everyday morning.</span>
        </aside>
        <div className="iphone">
          <div className="iphone-screen">
            <div className="ios-status">
              <strong>9:41</strong>
              <div className="dynamic-island" />
              <div className="status-symbols">
                <svg width="16" height="12" viewBox="0 0 16 12" fill="currentColor">
                  <rect x="0" y="8" width="3" height="4" rx=".7" />
                  <rect x="4" y="5" width="3" height="7" rx=".7" />
                  <rect x="8" y="2" width="3" height="10" rx=".7" />
                  <rect x="12" width="3" height="12" rx=".7" />
                </svg>
                <svg
                  width="16"
                  height="13"
                  viewBox="0 0 18 14"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="1.8"
                  strokeLinecap="round"
                >
                  <path d="M2 4a11 11 0 0 1 14 0M4.5 7a7 7 0 0 1 9 0M7 10a3 3 0 0 1 4 0" />
                  <circle cx="9" cy="13" r=".7" fill="currentColor" stroke="none" />
                </svg>
                <span className="ios-battery">
                  <i />
                </span>
              </div>
            </div>
            <div className="ios-scroll" ref={scrollRef}>
              <div className="ios-app-header">
                <button className="ios-wordmark" onClick={() => setTab(0)}>
                  <Icon name="sun" size={25} />
                  모닝모닝
                </button>
                <button
                  className="ios-notification"
                  aria-label="알림"
                  onClick={() => setSheet("notice")}
                >
                  <Icon name="bell" size={22} />
                  <span />
                </button>
              </div>
              {tab === 0 && (
                <>
                  <section className="ios-welcome">
                    <div className="ios-date">
                      6월 18일 수요일{" "}
                      <span>
                        서울 21° <Icon name="sun" size={13} />
                      </span>
                    </div>
                    <h2>
                      좋은 아침이에요,
                      <br />
                      <strong>지수님.</strong> <span>오늘도 든든하게!</span>
                    </h2>
                  </section>
                  <button className="ios-route-pill" onClick={() => setTab(1)}>
                    <span>
                      <Icon name="pin" size={17} />
                    </span>
                    <b>{start}</b>
                    <Icon name="arrow" size={12} />
                    <b>회사</b>
                    <Icon name="chevron" size={15} />
                  </button>
                  {activeOrder ? (
                    <section className="ios-live-order">
                      <span className="ios-live-label">
                        <i /> 아침을 준비하고 있어요
                      </span>
                      <h3>{activeOrder.meal.name}</h3>
                      <p>
                        {activeOrder.meal.shop} · {activeOrder.time} 픽업
                      </p>
                      <div>
                        <span>
                          내 픽업 번호<strong>{activeOrder.id}</strong>
                        </span>
                        <button className="ios-cta" onClick={() => pickup(activeOrder.id)}>
                          픽업 완료 <Icon name="check" size={17} />
                        </button>
                      </div>
                      <small>체험용 주문 · 실제 매장 전송 없음</small>
                    </section>
                  ) : (
                    <section className="ios-hero">
                      <img
                        src="/images/morning-breakfast.png"
                        alt="치아바타 샌드위치와 아이스 라테"
                      />
                      <div className="ios-hero-copy">
                        <span>YOUR MORNING, READY.</span>
                        <h3>
                          출근길은 그대로,
                          <br />
                          아침은 더 든든하게.
                        </h3>
                        <p>오늘도 나를 챙기는 가장 쉬운 방법</p>
                      </div>
                      <button onClick={() => openOrder(meals[0])}>
                        오늘의 아침 주문하기{" "}
                        <span>
                          <Icon name="arrow" size={18} />
                        </span>
                      </button>
                    </section>
                  )}
                  <section className="ios-section">
                    <div className="ios-section-title">
                      <div>
                        <span>JUST FOR YOU</span>
                        <h3>가는 길에, 이 아침 어때요?</h3>
                      </div>
                      <button onClick={() => setTab(1)}>
                        전체 보기 <Icon name="chevron" size={12} />
                      </button>
                    </div>
                    <div className="ios-food-scroll">
                      {meals.map((m) => (
                        <article className="ios-food-card" key={m.id}>
                          <button onClick={() => openOrder(m)} className="ios-food-img">
                            <img
                              src={m.image}
                              alt={m.name}
                              style={{ objectPosition: m.position }}
                            />
                            <span>
                              <Icon name="route" size={11} /> 도보 {m.distance}분
                            </span>
                          </button>
                          <button
                            className={`ios-food-heart ${favorites.includes(m.id) ? "saved" : ""}`}
                            aria-label={`${m.name} 찜하기`}
                            onClick={() => toggleFavorite(m.id)}
                          >
                            <Icon name="heart" size={16} />
                          </button>
                          <p>{m.shop}</p>
                          <button className="ios-food-name" onClick={() => openOrder(m)}>
                            {m.name}
                          </button>
                          <div className="ios-food-price">
                            <em>15%</em>
                            <strong>
                              {won(m.price)}
                              <small>원</small>
                            </strong>
                            <button aria-label={`${m.name} 주문`} onClick={() => openOrder(m)}>
                              <Icon name="plus" size={18} />
                            </button>
                          </div>
                        </article>
                      ))}
                    </div>
                  </section>
                  <button className="ios-challenge-teaser" onClick={() => setTab(3)}>
                    <span>
                      <Icon name="gift" size={23} />
                    </span>
                    <div>
                      <b>
                        {stamps === 3 ? "이번 주 모닝 챌린지 달성!" : "아침 한 번 더, 1,000P 선물!"}
                      </b>
                      <p>나를 챙긴 아침이 벌써 {stamps}번이에요</p>
                    </div>
                    <Icon name="chevron" size={16} />
                  </button>
                  <section className="ios-section ios-home-routine">
                    <div className="ios-section-title">
                      <h3>이번 주, 나의 아침</h3>
                      <button onClick={() => setTab(2)}>
                        루틴 보기 <Icon name="chevron" size={12} />
                      </button>
                    </div>
                    <div className="ios-mini-week">
                      {weekdays.map((d, i) => (
                        <button
                          key={d}
                          onClick={() => {
                            setEditingDay(i);
                            setTab(2);
                          }}
                          className={i === 2 ? "is-today" : ""}
                        >
                          <span>{d}</span>
                          <span className={days.includes(i) ? "planned" : ""}>
                            {days.includes(i) ? (
                              <Icon name={i < 2 ? "check" : "coffee"} size={18} />
                            ) : (
                              <span>–</span>
                            )}
                          </span>
                          {i === 2 && <i />}
                        </button>
                      ))}
                    </div>
                  </section>
                </>
              )}
              {tab === 1 && (
                <>
                  <section className="ios-page-title">
                    <span>ON YOUR WAY</span>
                    <h2>내 출근길</h2>
                    <p>돌아가지 않고, 가는 길에 픽업해요.</p>
                  </section>
                  <div className="ios-map">
                    <svg viewBox="0 0 360 230" aria-label="여의도 예시 출근길 지도" role="img">
                      <rect width="360" height="230" fill="#f0f0e4" />
                      <path
                        d="M-20 50H380M-20 160H380M70-10V250M260-10V250"
                        stroke="#fffdf5"
                        strokeWidth="20"
                      />
                      <path
                        d="M-20 50H380M-20 160H380M70-10V250M260-10V250"
                        stroke="#dedfcf"
                        strokeWidth="1"
                      />
                      <rect x="101" y="80" width="120" height="51" rx="12" fill="#dce4ce" />
                      <path
                        d="M70 195V160H166V50H260V27"
                        fill="none"
                        stroke="#f08a59"
                        strokeWidth="5"
                        strokeLinecap="round"
                        strokeDasharray="1 9"
                      />
                      <circle cx="70" cy="195" r="7" fill="#fff" stroke="#8e9b77" strokeWidth="4" />
                      <circle cx="260" cy="27" r="7" fill="#8e9b77" />
                      <rect x="137" y="72" width="58" height="28" rx="14" fill="#ee7544" />
                      <text
                        x="166"
                        y="90"
                        textAnchor="middle"
                        fill="white"
                        fontSize="10"
                        fontWeight="700"
                      >
                        PICK UP
                      </text>
                      <text x="105" y="210" fill="#8e9582" fontSize="10">
                        여의도역
                      </text>
                      <text x="225" y="185" fill="#a2ab91" fontSize="10">
                        여의도 공원
                      </text>
                      <text x="20" y="25" fill="#a2ab91" fontSize="8">
                        예시 동선 · 실제 지도 아님
                      </text>
                    </svg>
                    <button onClick={() => setSheet("route")}>
                      <Icon name="route" size={14} /> 동선 변경
                    </button>
                  </div>
                  <div className="ios-route-caption">
                    <b>{start}</b>
                    <Icon name="arrow" size={14} />
                    <b>{end}</b>
                    <span>도보 8분</span>
                  </div>
                  <div className="ios-search">
                    <Icon name="search" size={18} />
                    <input
                      placeholder="메뉴 또는 매장 검색"
                      value={search}
                      onChange={(e) => setSearch(e.target.value)}
                    />
                  </div>
                  <div className="ios-chips">
                    {["전체", "샌드위치", "요거트", "찜한 메뉴"].map((f) => (
                      <button
                        key={f}
                        onClick={() => setFilter(f)}
                        className={filter === f ? "selected" : ""}
                      >
                        {f}
                      </button>
                    ))}
                  </div>
                  <div className="ios-store-list">
                    {filteredMeals.map((m) => (
                      <article key={m.id}>
                        <button onClick={() => openOrder(m)}>
                          <img src={m.image} alt={m.name} style={{ objectPosition: m.position }} />
                        </button>
                        <div>
                          <span>동선에서 도보 {m.distance}분</span>
                          <h3>{m.shop}</h3>
                          <p>{m.name}</p>
                          <strong>{won(m.price)}원</strong>
                        </div>
                        <button
                          className={`ios-list-heart ${favorites.includes(m.id) ? "saved" : ""}`}
                          aria-label="찜하기"
                          onClick={() => toggleFavorite(m.id)}
                        >
                          <Icon name="heart" size={18} />
                        </button>
                      </article>
                    ))}
                    {filteredMeals.length === 0 && (
                      <div className="ios-empty">
                        <Icon name="search" size={30} />
                        <p>
                          표시할 메뉴가 없어요.
                          <br />
                          다른 검색어나 필터를 선택해 보세요.
                        </p>
                      </div>
                    )}
                  </div>
                </>
              )}
              {tab === 2 && (
                <>
                  <section className="ios-page-title">
                    <span>MY MORNING RHYTHM</span>
                    <h2>나의 아침 루틴</h2>
                    <p>고민은 줄이고, 좋은 습관은 더하고.</p>
                  </section>
                  <div className="ios-routine-summary">
                    <Icon name="sun" size={37} />
                    <div>
                      <span>이번 주 나와의 약속</span>
                      <h3>일주일에 {days.length}번, 든든하게.</h3>
                      <p>
                        예상 금액 {won(days.reduce((sum, i) => sum + meals[dayMeals[i]].price, 0))}
                        원
                      </p>
                    </div>
                  </div>
                  <section className="ios-section">
                    <div className="ios-section-title">
                      <h3>아침을 챙길 요일</h3>
                      <span className="ios-small-label">요일을 눌러 설정하세요</span>
                    </div>
                    <div className="ios-week-select">
                      {weekdays.map((d, i) => (
                        <button
                          key={d}
                          className={`${days.includes(i) ? "enabled" : ""} ${editingDay === i ? "editing" : ""}`}
                          onClick={() => setEditingDay(i)}
                        >
                          <span>{d}</span>
                          <strong>{16 + i}</strong>
                          <i>
                            {days.includes(i) ? (
                              <Icon name="check" size={12} />
                            ) : (
                              <Icon name="plus" size={12} />
                            )}
                          </i>
                        </button>
                      ))}
                    </div>
                    <div className="ios-settings-group">
                      <div className="ios-setting-row">
                        <div>
                          <b>{weekdays[editingDay]}요일 아침 챙기기</b>
                          <small>내 루틴에 이 요일을 추가해요</small>
                        </div>
                        <button
                          role="switch"
                          aria-checked={days.includes(editingDay)}
                          aria-label={`${weekdays[editingDay]}요일 루틴`}
                          className={`ios-toggle ${days.includes(editingDay) ? "on" : ""}`}
                          onClick={() =>
                            setDays((old) =>
                              old.includes(editingDay)
                                ? old.filter((i) => i !== editingDay)
                                : [...old, editingDay],
                            )
                          }
                        >
                          <span />
                        </button>
                      </div>
                      <label className="ios-native-field">
                        <span>아침 메뉴</span>
                        <select
                          value={dayMeals[editingDay]}
                          onChange={(e) =>
                            setDayMeals((old) =>
                              old.map((v, i) => (i === editingDay ? Number(e.target.value) : v)),
                            )
                          }
                        >
                          {meals.map((m, i) => (
                            <option value={i} key={m.id}>
                              {m.name}
                            </option>
                          ))}
                        </select>
                      </label>
                      <label className="ios-native-field">
                        <span>픽업 시간</span>
                        <select value={time} onChange={(e) => setTime(e.target.value)}>
                          {["08:20", "08:30", "08:40", "08:50", "09:00"].map((t) => (
                            <option key={t}>{t}</option>
                          ))}
                        </select>
                      </label>
                    </div>
                    <div className="ios-tip">
                      <Icon name="bell" size={18} />
                      <p>
                        내 리듬에 맞는 아침을 미리 골라두세요.
                        <br />
                        실제 자동 주문·알림은 전송되지 않아요.
                      </p>
                    </div>
                    <button
                      className="ios-cta ios-wide"
                      onClick={() => setToast("나만의 아침 루틴을 설정했어요.")}
                    >
                      루틴 설정 완료 <Icon name="check" size={18} />
                    </button>
                  </section>
                </>
              )}
              {tab === 3 && (
                <>
                  <section className="ios-page-title">
                    <span>SMALL HABITS, HAPPY REWARDS</span>
                    <h2>좋은 습관의 선물</h2>
                    <p>나를 챙긴 아침만큼, 차곡차곡.</p>
                  </section>
                  <div className="ios-points">
                    <span>나의 모닝 포인트</span>
                    <h3>
                      {won(2400 + (claimed ? 1000 : 0))}
                      <small>P</small>
                    </h3>
                    <Icon name="gift" size={79} />
                    <p>작은 아침이 모여, 기분 좋은 혜택이 돼요.</p>
                  </div>
                  <section className="ios-challenge">
                    <div className="ios-section-title">
                      <h3>이번 주 모닝 챌린지</h3>
                      <span className="ios-small-label">6.16 – 6.20</span>
                    </div>
                    <h4>
                      세 번의 아침,
                      <br />
                      하나의 좋은 습관.
                    </h4>
                    <p>
                      주 3회 아침을 챙기면 <b>1,000P</b> 선물!
                    </p>
                    <div className="ios-big-stamps">
                      {[0, 1, 2].map((i) => (
                        <div key={i}>
                          <span className={stamps > i ? "filled" : ""}>
                            <Icon name={stamps > i ? "sun" : "gift"} size={32} />
                          </span>
                          <small>{i + 1}번째 아침</small>
                        </div>
                      ))}
                    </div>
                    <div className="ios-progress">
                      <span style={{ width: `${(stamps / 3) * 100}%` }} />
                    </div>
                    <div className="ios-progress-caption">
                      <span>
                        {stamps === 3
                          ? "이번 주 목표를 달성했어요!"
                          : "한 번만 더 먹으면 목표 달성!"}
                      </span>
                      <b>{stamps} / 3회</b>
                    </div>
                    <button
                      disabled={stamps < 3 || claimed}
                      className="ios-cta ios-wide"
                      onClick={() => {
                        setClaimed(true);
                        setToast("1,000P 선물을 받았어요!");
                      }}
                    >
                      {claimed
                        ? "보상 받기 완료"
                        : stamps === 3
                          ? "1,000P 보상 받기"
                          : "아침 한 번 더 먹고 선물받기"}
                    </button>
                  </section>
                  <p className="ios-demo-note">데모 주문 후 픽업을 완료하면 챌린지를 달성해요.</p>
                </>
              )}
              {tab === 4 && (
                <>
                  <section className="ios-page-title">
                    <span>MY LITTLE MORNING</span>
                    <h2>지수님의 모닝</h2>
                    <p>오늘도 나를 챙기는 당신을 응원해요.</p>
                  </section>
                  <div className="ios-profile-card">
                    <span>지</span>
                    <div>
                      <b>지수님</b>
                      <p>좋은 아침을 만드는 중</p>
                    </div>
                    <Icon name="sun" size={28} />
                  </div>
                  <section className="ios-section">
                    <div className="ios-section-title">
                      <h3>나의 주문 내역</h3>
                      <span className="ios-small-label">{orders.length}개의 아침</span>
                    </div>
                    {orders.length === 0 ? (
                      <div className="ios-empty">
                        <Icon name="bag" size={34} />
                        <h3>첫 번째 모닝을 기다려요</h3>
                        <p>가는 길에 픽업할 아침을 골라보세요.</p>
                        <button className="ios-cta" onClick={() => setTab(1)}>
                          아침 둘러보기 <Icon name="arrow" size={16} />
                        </button>
                      </div>
                    ) : (
                      orders.map((o) => (
                        <article className="ios-order-history" key={o.id}>
                          <div>
                            <span className={o.picked ? "done" : ""}>
                              {o.picked ? "픽업 완료" : "준비 중"}
                            </span>
                            <small>
                              {o.time} · {o.id}
                            </small>
                          </div>
                          <h3>{o.meal.name}</h3>
                          <p>
                            {o.meal.shop} · {o.drink}
                          </p>
                          <strong>{won(o.meal.price)}원</strong>
                          <button
                            className={o.picked ? "ios-reorder" : "ios-cta ios-wide"}
                            onClick={() => (o.picked ? openOrder(o.meal) : pickup(o.id))}
                          >
                            {o.picked ? "다시 주문하기" : `픽업 완료하기 · ${o.id}`}
                          </button>
                        </article>
                      ))
                    )}
                  </section>
                  <div className="ios-about">
                    <Icon name="sun" size={22} />
                    <b>morning morning</b>
                    <p>
                      iOS 앱 인터랙티브 프로토타입
                      <br />
                      실제 결제·GPS·매장 연동 없음
                      <br />
                      새로고침 시 체험 데이터가 초기화됩니다.
                    </p>
                  </div>
                </>
              )}
              <div className="ios-scroll-bottom" />
            </div>
            <nav className="ios-tabbar" aria-label="iOS 앱 메뉴">
              {tabs.map((t, i) => (
                <button
                  key={t.label}
                  onClick={() => setTab(i)}
                  className={tab === i ? "selected" : ""}
                  aria-current={tab === i ? "page" : undefined}
                >
                  <Icon name={t.icon} size={23} />
                  <span>{t.label}</span>
                  {tab === i && <i />}
                </button>
              ))}
            </nav>
            <div className="ios-home-indicator">
              <span />
            </div>
            {toast && (
              <div className="ios-toast" role="status">
                <Icon name="check" size={17} />
                {toast}
              </div>
            )}
          </div>
        </div>
        <aside className="ios-side-note">
          <span>MADE FOR iOS</span>
          <div />
          <p>
            익숙한 인터랙션에
            <br />
            모닝모닝의 따뜻함을 담아.
          </p>
          <small>
            직접 터치하며 체험해 보세요.
            <br />
            실제 결제는 발생하지 않아요.
          </small>
        </aside>
      </div>
      <footer className="ios-studio-footer">
        <span>© 2025 MORNING MORNING</span>
        <span>작은 아침, 더 나은 하루.</span>
      </footer>
      <dialog
        className="ios-sheet"
        ref={dialogRef}
        aria-labelledby="ios-sheet-title"
        onCancel={() => setSheet(null)}
        onClick={(e) => {
          if (e.target === e.currentTarget) setSheet(null);
        }}
      >
        <div className="ios-sheet-handle" />
        <div className="ios-sheet-header">
          <h2 id="ios-sheet-title">
            {sheet === "order" ? "오늘의 아침" : sheet === "route" ? "출근길 설정" : "모닝 알림"}
          </h2>
          <button aria-label="닫기" onClick={() => setSheet(null)}>
            <Icon name="close" size={18} />
          </button>
        </div>
        {sheet === "order" &&
          (activeOrder ? (
            <div className="ios-sheet-body">
              <div className="ios-tip">
                <Icon name="bag" size={22} />
                <p>
                  준비 중인 아침이 있어요.
                  <br />
                  먼저 픽업한 후 새 주문을 해주세요.
                </p>
              </div>
              <button className="ios-cta ios-wide" onClick={orderMeal}>
                진행 중인 주문 보기
              </button>
            </div>
          ) : (
            <div className="ios-sheet-body">
              <div className="ios-checkout-meal">
                <img src={meal.image} alt={meal.name} style={{ objectPosition: meal.position }} />
                <div>
                  <span>{meal.shop}</span>
                  <h3>{meal.name}</h3>
                  <b>{won(meal.price)}원</b>
                </div>
              </div>
              <div className="ios-settings-group">
                <label className="ios-native-field">
                  <span>음료</span>
                  <select value={drink} onChange={(e) => setDrink(e.target.value)}>
                    <option>아이스 아메리카노</option>
                    <option>따뜻한 아메리카노</option>
                    <option>물로 변경</option>
                  </select>
                </label>
                <label className="ios-native-field">
                  <span>픽업 시간</span>
                  <select value={time} onChange={(e) => setTime(e.target.value)}>
                    {["08:20", "08:30", "08:40", "08:50", "09:00"].map((t) => (
                      <option key={t}>{t}</option>
                    ))}
                  </select>
                </label>
              </div>
              <div className="ios-tip">
                <Icon name="clock" size={18} />
                <p>
                  음료와 식사를 함께 준비해요.
                  <br />
                  {time}에 매장에서 픽업 번호를 보여주세요.
                </p>
              </div>
              <div className="ios-checkout-total">
                <span>총 주문 금액</span>
                <b>{won(meal.price)}원</b>
              </div>
              <button className="ios-cta ios-wide" onClick={orderMeal}>
                {won(meal.price)}원 데모 주문하기 <Icon name="arrow" size={18} />
              </button>
              <p className="ios-demo-note">실제 결제나 매장 주문이 발생하지 않는 체험입니다.</p>
            </div>
          ))}
        {sheet === "route" && (
          <form
            className="ios-sheet-body"
            onSubmit={(e) => {
              e.preventDefault();
              if (!start.trim() || !end.trim()) return;
              setSheet(null);
              setToast("나의 출근길을 변경했어요.");
            }}
          >
            <label className="ios-route-field">
              출발 장소
              <input
                required
                value={start}
                onChange={(e) => setStart(e.target.value)}
                pattern=".*\S.*"
              />
            </label>
            <label className="ios-route-field">
              도착 장소
              <input
                required
                value={end}
                onChange={(e) => setEnd(e.target.value)}
                pattern=".*\S.*"
              />
            </label>
            <div className="ios-tip">
              <Icon name="pin" size={18} />
              <p>
                장소 이름을 변경하는 체험입니다.
                <br />
                실제 지도 검색·경로 계산은 지원하지 않아요.
              </p>
            </div>
            <button type="submit" className="ios-cta ios-wide">
              출근길 설정 완료 <Icon name="check" size={18} />
            </button>
          </form>
        )}
        {sheet === "notice" && (
          <div className="ios-sheet-body">
            <div className="ios-notice-item">
              <span>
                <Icon name="sun" size={25} />
              </span>
              <div>
                <h3>{activeOrder ? "아침을 준비하고 있어요" : "오늘도 좋은 아침이에요"}</h3>
                <p>
                  {activeOrder
                    ? `${activeOrder.time}에 ${activeOrder.meal.shop}에서 만나요.`
                    : "오늘의 추천 메뉴와 함께 든든한 하루를 시작해 보세요."}
                </p>
                <small>방금 전 · 데모 알림</small>
              </div>
            </div>
          </div>
        )}
      </dialog>
    </div>
  );
}
