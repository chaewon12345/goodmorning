import { useEffect, useRef, useState } from "react";
import type { ReactNode } from "react";

type IconName =
  | "home"
  | "route"
  | "calendar"
  | "gift"
  | "bag"
  | "arrow"
  | "chevron"
  | "pin"
  | "clock"
  | "bell"
  | "sun"
  | "check"
  | "plus"
  | "close"
  | "heart"
  | "settings"
  | "help"
  | "search"
  | "leaf"
  | "coffee"
  | "sparkles"
  | "logout";
export function Icon({
  name,
  size = 20,
  ...props
}: {
  name: IconName;
  size?: number;
  className?: string;
}) {
  const paths: Record<IconName, ReactNode> = {
    home: (
      <>
        <path d="m3 10 9-7 9 7v10a1 1 0 0 1-1 1h-5v-7H9v7H4a1 1 0 0 1-1-1Z" />
      </>
    ),
    route: (
      <>
        <circle cx="6" cy="5" r="2" />
        <circle cx="18" cy="19" r="2" />
        <path d="M6 7v7a4 4 0 0 0 4 4h6M18 17V9a4 4 0 0 0-4-4h-3" />
      </>
    ),
    calendar: (
      <>
        <rect x="3" y="5" width="18" height="16" rx="3" />
        <path d="M7 3v4m10-4v4M3 11h18m-13 4h2m4 0h2" />
      </>
    ),
    gift: (
      <>
        <rect x="3" y="8" width="18" height="5" rx="1" />
        <path d="M5 13v8h14v-8M12 8v13" />
        <path d="M12 8C5 8 5 2 8 3c3 0 4 5 4 5Zm0 0c7 0 7-6 4-5-3 0-4 5-4 5Z" />
      </>
    ),
    bag: (
      <>
        <path d="M5 7h14l2 14H3L5 7Z" />
        <path d="M8 8V6a4 4 0 0 1 8 0v2" />
      </>
    ),
    arrow: (
      <>
        <path d="M4 12h15m-6-6 6 6-6 6" />
      </>
    ),
    chevron: <path d="m9 5 7 7-7 7" />,
    pin: (
      <>
        <path d="M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 1 1 16 0Z" />
        <circle cx="12" cy="10" r="2.5" />
      </>
    ),
    clock: (
      <>
        <circle cx="12" cy="12" r="9" />
        <path d="M12 7v5l3 2" />
      </>
    ),
    bell: (
      <>
        <path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9M10 21h4" />
      </>
    ),
    sun: (
      <>
        <circle cx="12" cy="12" r="4" />
        <path d="M12 1v2m0 18v2M1 12h2m18 0h2M4.2 4.2l1.5 1.5m12.6 12.6 1.5 1.5m0-15.6-1.5 1.5M5.7 18.3l-1.5 1.5" />
      </>
    ),
    check: <path d="m5 12 4 4L19 6" />,
    plus: <path d="M12 5v14M5 12h14" />,
    close: <path d="m6 6 12 12M6 18 18 6" />,
    heart: (
      <path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1.1-1.1a5.5 5.5 0 0 0-7.8 7.8L12 21l8.8-8.6a5.5 5.5 0 0 0 0-7.8Z" />
    ),
    settings: (
      <>
        <path d="m9 3-1 3-3 1-2 4 2 2v4l4 2 3-1 3 1 4-2v-4l2-2-2-4-3-1-1-3Z" />
        <circle cx="12" cy="11" r="3" />
      </>
    ),
    help: (
      <>
        <circle cx="12" cy="12" r="9" />
        <path d="M9.5 8a2.5 2.5 0 1 1 4 2c-1.5 1-1.5 1.5-1.5 3m0 3h.01" />
      </>
    ),
    search: (
      <>
        <circle cx="10.5" cy="10.5" r="6.5" />
        <path d="m16 16 5 5" />
      </>
    ),
    leaf: (
      <>
        <path d="M20 3C8 2 2 8 5 15s16 6 15-12Z" />
        <path d="M3 21 15 9" />
      </>
    ),
    coffee: (
      <>
        <path d="M4 8h13v9a4 4 0 0 1-4 4H8a4 4 0 0 1-4-4Zm13 1h2a3 3 0 0 1 0 6h-2M7 2v3m4-3v3m4-3v3" />
      </>
    ),
    sparkles: (
      <>
        <path d="m12 3 2.5 6.5L21 12l-6.5 2.5L12 21l-2.5-6.5L3 12l6.5-2.5ZM20 2v4m-2-2h4" />
      </>
    ),
    logout: (
      <>
        <path d="M9 4H4v16h5m5-13 5 5-5 5m-6-5h13" />
      </>
    ),
  };
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.7"
      strokeLinecap="round"
      strokeLinejoin="round"
      {...props}
    >
      {paths[name]}
    </svg>
  );
}

export const meals = [
  {
    id: 1,
    name: "에그 치아바타 & 아메리카노",
    shop: "브레드앤코 여의도점",
    price: 5900,
    original: 6900,
    kcal: 385,
    distance: 2,
    tag: "오늘의 추천",
    category: "샌드위치",
    image: "/images/morning-breakfast.png",
    position: "66% 55%",
  },
  {
    id: 2,
    name: "그릭 요거트 & 그래놀라",
    shop: "요거트룸 IFC점",
    price: 4900,
    original: 5800,
    kcal: 285,
    distance: 3,
    tag: "가볍고 든든하게",
    category: "요거트",
    image:
      "https://images.unsplash.com/photo-1488477181946-6428a0291777?auto=format&fit=crop&w=700&q=85",
    position: "center",
  },
  {
    id: 3,
    name: "아보카도 에그 샌드위치",
    shop: "그린테이블 여의도점",
    price: 6400,
    original: 7500,
    kcal: 420,
    distance: 4,
    tag: "단백질 가득",
    category: "샌드위치",
    image:
      "https://images.unsplash.com/photo-1525351484163-7529414344d8?auto=format&fit=crop&w=700&q=85",
    position: "center",
  },
];
type Meal = (typeof meals)[number];
type Order = { meal: Meal; time: string; picked: boolean; number: string };
const navigation: { label: string; icon: IconName }[] = [
  { label: "오늘의 모닝", icon: "home" },
  { label: "출근길 매장", icon: "route" },
  { label: "나의 루틴", icon: "calendar" },
  { label: "챌린지 & 리워드", icon: "gift" },
  { label: "주문 내역", icon: "bag" },
];
const money = (n: number) => n.toLocaleString("ko-KR");

function Modal({
  title,
  children,
  onClose,
}: {
  title: string;
  children: ReactNode;
  onClose: () => void;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const dialog = ref.current;
    dialog?.showModal();
    return () => dialog?.close();
  }, []);
  return (
    <dialog
      ref={ref}
      className="modal"
      onCancel={onClose}
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div className="modal-header">
        <h2>{title}</h2>
        <button className="icon-button" aria-label="닫기" onClick={onClose}>
          <Icon name="close" />
        </button>
      </div>
      {children}
    </dialog>
  );
}

export default function App() {
  const [page, setPage] = useState("오늘의 모닝");
  const [modal, setModal] = useState<
    "order" | "route" | "routine" | "reward" | "help" | "notifications" | null
  >(null);
  const [selectedMeal, setSelectedMeal] = useState(meals[0]);
  const [order, setOrder] = useState<Order | null>(null);
  const [history, setHistory] = useState<Order[]>([]);
  const [favorites, setFavorites] = useState<number[]>([]);
  const [time, setTime] = useState("08:40");
  const [drink, setDrink] = useState("아이스 아메리카노");
  const [days, setDays] = useState([0, 2, 4]);
  const [routineMeals, setRoutineMeals] = useState([0, 1, 0, 2, 2]);
  const [editingDay, setEditingDay] = useState(0);
  const [start, setStart] = useState("여의도역 3번 출구");
  const [destination, setDestination] = useState("원센티널 오피스");
  const [routeDraft, setRouteDraft] = useState({ start, destination });
  const [category, setCategory] = useState("전체");
  const [search, setSearch] = useState("");
  const [toast, setToast] = useState("");
  const [coupon, setCoupon] = useState(false);
  const [diet, setDiet] = useState("균형 잡힌 식사");
  const stamps = Math.min(3, 2 + history.filter((item) => item.picked).length);
  const notify = (message: string) => setToast(message);
  useEffect(() => {
    if (toast) {
      const id = setTimeout(() => setToast(""), 3500);
      return () => clearTimeout(id);
    }
  }, [toast]);
  const openOrder = (meal: Meal) => {
    setSelectedMeal(meal);
    setDrink("아이스 아메리카노");
    setModal("order");
  };
  const submitOrder = () => {
    const nextOrder = {
      meal: selectedMeal,
      time,
      picked: false,
      number: `M${String(history.length + 128).padStart(3, "0")}`,
    };
    setOrder(nextOrder);
    setHistory((h) => [nextOrder, ...h]);
    setModal(null);
    setPage("오늘의 모닝");
    notify("주문이 접수되었어요. 매장에서 아침을 준비할게요!");
  };
  const pickUp = () => {
    if (!order) return;
    setOrder({ ...order, picked: true });
    setHistory((h) =>
      h.map((item) => (item.number === order.number ? { ...item, picked: true } : item)),
    );
    notify("픽업 완료! 오늘도 든든한 아침, 스탬프가 적립됐어요.");
  };
  const goTo = (next: string) => {
    setPage(next);
    setSearch("");
    setCategory("전체");
  };

  function MealCard({ meal }: { meal: Meal }) {
    return (
      <article className="meal-card">
        <button
          className="meal-image-button"
          onClick={() => openOrder(meal)}
          aria-label={`${meal.name} 주문하기`}
        >
          <img src={meal.image} style={{ objectPosition: meal.position }} alt={meal.name} />
          <span className={`food-tag tag-${meal.id}`}>
            {meal.id === 1 && <Icon name="sparkles" size={12} />}
            {meal.tag}
          </span>
        </button>
        <button
          className={`favorite ${favorites.includes(meal.id) ? "is-favorite" : ""}`}
          aria-label={`${meal.name} ${favorites.includes(meal.id) ? "찜 해제" : "찜하기"}`}
          onClick={() =>
            setFavorites((v) =>
              v.includes(meal.id) ? v.filter((id) => id !== meal.id) : [...v, meal.id],
            )
          }
        >
          <Icon name="heart" size={17} />
        </button>
        <div className="meal-details">
          <div className="shop-name">
            {meal.shop}
            <span>
              <Icon name="route" size={12} /> {meal.distance}분
            </span>
          </div>
          <button className="meal-title" onClick={() => openOrder(meal)}>
            {meal.name}
          </button>
          <p className="meal-meta">
            {meal.kcal} kcal <span>·</span> 음료 포함 세트
          </p>
          <div className="meal-price">
            <strong>
              <em>15%</em> {money(meal.price)}
              <small>원</small>
            </strong>
            <del>{money(meal.original)}원</del>
            <button
              className="add-meal"
              onClick={() => openOrder(meal)}
              aria-label={`${meal.name} 주문`}
            >
              <Icon name="plus" size={18} />
            </button>
          </div>
        </div>
      </article>
    );
  }
  function RoutePanel() {
    return (
      <section className="panel route-panel">
        <div className="section-heading">
          <h2>나의 출근길</h2>
          <button
            className="text-link"
            onClick={() => {
              setRouteDraft({ start, destination });
              setModal("route");
            }}
          >
            동선 변경 <Icon name="chevron" size={12} />
          </button>
        </div>
        <div className="route-location">
          <span className="route-dot" />
          <div>
            <span className="muted-label">출발</span>
            <strong>{start}</strong>
          </div>
          <span className="walk-pill">도보 8분</span>
        </div>
        <div className="route-store">
          <span className="route-store-icon">
            <Icon name="coffee" size={16} />
          </span>
          <div>
            <strong>브레드앤코 여의도점</strong>
            <span>
              동선에서 30m <b>·</b> 대기 없이 픽업
            </span>
          </div>
          <span className="tiny-pill">PICK UP</span>
        </div>
        <div className="route-location destination">
          <span className="route-dot end" />
          <div>
            <span className="muted-label">도착</span>
            <strong>{destination}</strong>
          </div>
          <span className="arrival-time">08:50</span>
        </div>
        <div className="route-note">
          <Icon name="check" size={14} /> 돌아가지 않고, 가는 길에 픽업해요
        </div>
      </section>
    );
  }
  function RewardPanel() {
    return (
      <section className="panel reward-panel">
        <div className="section-heading">
          <h2>차곡차곡, 모닝 챌린지</h2>
          <span className="week-label">이번 주</span>
        </div>
        <p>일주일에 3번, 나를 챙기는 작은 습관</p>
        <div className="stamps">
          {[0, 1, 2].map((n) => (
            <div key={n} className={`stamp ${stamps > n ? "stamped" : ""}`}>
              {stamps > n ? <Icon name="sun" size={28} /> : <Icon name="gift" size={25} />}
              <span>{n + 1}번째 아침</span>
            </div>
          ))}
        </div>
        <div className="challenge-progress">
          <span>
            {stamps === 3 ? (
              "이번 주 목표를 달성했어요!"
            ) : (
              <>
                한 번만 더 먹으면 <strong>1,000P</strong> 선물!
              </>
            )}
          </span>
          <strong>
            {stamps}
            <i> / 3회</i>
          </strong>
        </div>
        <div className="progress-track">
          <div style={{ width: `${(stamps / 3) * 100}%` }} />
        </div>
        <button className="reward-link" onClick={() => setPage("챌린지 & 리워드")}>
          내 리워드 확인하기 <Icon name="arrow" size={15} />
        </button>
      </section>
    );
  }
  function WeekRoutine({ expanded = false }: { expanded?: boolean }) {
    return (
      <section className={`panel routine-panel ${expanded ? "expanded" : ""}`}>
        <div className="section-heading">
          <div>
            <h2>
              이번 주 나의 아침 루틴 <span className="pill">주 {days.length}회</span>
            </h2>
            <p>고민은 줄이고, 든든한 아침은 미리 정해요.</p>
          </div>
          <button
            className="text-link"
            onClick={() => {
              setEditingDay(0);
              setModal("routine");
            }}
          >
            루틴 편집 <Icon name="chevron" size={13} />
          </button>
        </div>
        <div className="week-days">
          {["월", "화", "수", "목", "금"].map((day, i) => (
            <button
              key={day}
              className={`day-card ${i === 2 ? "today" : ""} ${days.includes(i) ? "scheduled" : ""}`}
              onClick={() => {
                setEditingDay(i);
                setModal("routine");
              }}
            >
              <div className="day-top">
                <span>
                  {day} <span className="date-num">{16 + i}</span>
                </span>
                {i === 2 && <b>TODAY</b>}
                {i < 2 && days.includes(i) && <Icon name="check" size={14} />}
              </div>
              {days.includes(i) ? (
                <>
                  <div className="day-meal-icon">
                    <Icon name={routineMeals[i] === 1 ? "leaf" : "coffee"} size={21} />
                  </div>
                  <strong>
                    {["에그 치아바타", "그릭 요거트", "아보카도 샌드"][routineMeals[i]]}
                  </strong>
                  <small>{time} 픽업</small>
                </>
              ) : (
                <div className="rest-day">
                  <Icon name="plus" size={20} />
                  <span>아침 추가하기</span>
                </div>
              )}
            </button>
          ))}
        </div>
      </section>
    );
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <button className="brand" onClick={() => goTo("오늘의 모닝")} aria-label="모닝모닝 홈">
          <span className="brand-symbol">
            <Icon name="sun" size={32} />
          </span>
          <span>
            모닝모닝<small>morning, made easy</small>
          </span>
        </button>
        <div className="workspace-label">MY MORNING</div>
        <nav>
          {navigation.map((item) => (
            <button
              key={item.label}
              onClick={() => goTo(item.label)}
              className={page === item.label ? "nav-item active" : "nav-item"}
            >
              <Icon name={item.icon} size={20} />
              <span>{item.label}</span>
              {item.label === "주문 내역" && order && (
                <span className="nav-count">{history.length}</span>
              )}
            </button>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="pass-card">
            <div className="pass-eyebrow">
              <Icon name="sparkles" size={14} /> MORNING PASS
            </div>
            <h3>좋은 아침을, 더 가볍게</h3>
            <p>매일 아침 최대 15% 할인받아요.</p>
            <button onClick={() => setModal("reward")}>
              모닝패스 알아보기 <Icon name="arrow" size={15} />
            </button>
            <div className="pass-sun">
              <Icon name="sun" size={76} />
            </div>
          </div>
          <button className="subnav" onClick={() => setModal("help")}>
            <Icon name="help" size={18} /> 이용 가이드 <Icon name="chevron" size={14} />
          </button>
          <button
            className="profile"
            onClick={() => {
              setEditingDay(0);
              setModal("routine");
            }}
          >
            <span className="avatar">지</span>
            <span>
              <strong>지수님</strong>
              <small>오늘도 좋은 아침이에요</small>
            </span>
            <Icon name="settings" size={17} />
          </button>
        </div>
      </aside>
      <div className="main-shell">
        <header className="topbar">
          <div className="breadcrumb">
            나를 위한 작은 아침 습관 <span>/</span> <strong>{page}</strong>
          </div>
          <div className="topbar-right">
            <span className="weather">
              <Icon name="sun" size={17} /> 서울 21°
            </span>
            <span className="topbar-divider" />
            <button
              className="notification-button icon-button"
              aria-label="알림 보기"
              onClick={() => setModal("notifications")}
            >
              <Icon name="bell" size={20} />
              <i />
            </button>
            <button
              className="mini-avatar"
              onClick={() => setModal("routine")}
              aria-label="나의 설정"
            >
              지
            </button>
          </div>
        </header>
        <main>
          <div className="page-heading">
            <div>
              <div className="eyebrow">A LITTLE MORNING, A BETTER DAY</div>
              <h1>
                {page === "오늘의 모닝" ? (
                  <>
                    좋은 아침이에요, 지수님
                    <span className="greeting-sun">
                      <Icon name="sun" size={30} />
                    </span>
                  </>
                ) : (
                  page
                )}
              </h1>
              <p>
                {page === "오늘의 모닝"
                  ? "바쁜 출근길에도, 나를 챙기는 아침은 잊지 마세요."
                  : page === "출근길 매장"
                    ? "매일 걷는 그 길에서, 마음에 드는 아침을 만나보세요."
                    : page === "나의 루틴"
                      ? "매일의 작은 선택이, 건강한 아침 습관이 되도록."
                      : page === "챌린지 & 리워드"
                        ? "나를 챙긴 아침만큼, 좋은 혜택이 차곡차곡."
                        : "모닝모닝과 함께한 든든한 아침을 확인해 보세요."}
              </p>
            </div>
            <div className="heading-date">
              <Icon name="calendar" size={15} /> 6월 18일 수요일{" "}
              <span className="demo-badge">DEMO</span>
            </div>
          </div>

          {page === "오늘의 모닝" && (
            <>
              {order && !order.picked ? (
                <section className="active-order">
                  <div className="order-live">
                    <span className="live-dot" /> 나의 아침을 준비하고 있어요
                  </div>
                  <div className="active-order-body">
                    <div>
                      <h2>{order.meal.name}</h2>
                      <p>
                        {order.meal.shop} · {order.time} 픽업 예정
                      </p>
                      <span>
                        픽업 번호 <strong>{order.number}</strong>
                      </span>
                    </div>
                    <button className="primary-button" onClick={pickUp}>
                      매장에서 픽업 완료 <Icon name="check" size={17} />
                    </button>
                  </div>
                  <small>프로토타입 체험 주문으로, 매장에 실제 주문은 전달되지 않습니다.</small>
                </section>
              ) : (
                <section className="hero">
                  <img
                    className="hero-photo"
                    src="/images/morning-breakfast.png"
                    alt="신선한 에그 치아바타와 아이스 라테가 놓인 아침 식탁"
                  />
                  <div className="hero-copy">
                    <span className="hero-eyebrow">
                      <span /> 오늘 아침도, 모닝모닝
                    </span>
                    <h2>
                      출근길은 그대로,
                      <br />
                      아침은 더 든든하게.
                    </h2>
                    <p>기다림 없이 픽업하는 나만의 아침 루틴</p>
                    <button className="primary-button" onClick={() => openOrder(meals[0])}>
                      오늘의 아침 주문하기 <Icon name="arrow" size={17} />
                    </button>
                    <div className="hero-caption">
                      <Icon name="clock" size={13} /> 1초 주문 <span>·</span> 가는 길에 픽업{" "}
                      <span>·</span> 든든한 하루
                    </div>
                  </div>
                  <div className="hero-photo-note">
                    <span className="note-dot" /> 아침 한 끼, 나를 위한 작은 여유
                  </div>
                  <span className="hero-page">
                    01 <i>/ 01</i>
                  </span>
                </section>
              )}
              <div className="dashboard-grid">
                <div className="dashboard-left">
                  <section className="recommendation">
                    <div className="section-heading">
                      <div>
                        <h2>
                          출근길에 딱 맞는 아침{" "}
                          <span className="orange-spark">
                            <Icon name="sparkles" size={18} />
                          </span>
                        </h2>
                        <p>지수님의 동선과 취향을 담아 골랐어요.</p>
                      </div>
                      <button className="text-link" onClick={() => goTo("출근길 매장")}>
                        전체 보기 <Icon name="chevron" size={13} />
                      </button>
                    </div>
                    <div className="meal-grid">
                      {meals.map((meal) => (
                        <MealCard key={meal.id} meal={meal} />
                      ))}
                    </div>
                  </section>
                  <WeekRoutine />
                </div>
                <div className="dashboard-right">
                  <RoutePanel />
                  <RewardPanel />
                </div>
              </div>
              <div className="bottom-note">
                <Icon name="leaf" size={15} />
                <span>든든한 아침 하나가, 하루의 기분을 바꾸니까.</span>
                <span className="bottom-wordmark">morning morning</span>
              </div>
            </>
          )}

          {page === "출근길 매장" && (
            <>
              <div className="explore-top">
                <div className="route-summary">
                  <Icon name="route" size={22} />
                  <div>
                    <strong>
                      {start} <span>→</span> {destination}
                    </strong>
                    <p>동선에서 5분 이내의 매장을 추천해 드려요.</p>
                  </div>
                  <button
                    className="secondary-button"
                    onClick={() => {
                      setRouteDraft({ start, destination });
                      setModal("route");
                    }}
                  >
                    동선 변경
                  </button>
                </div>
                <label className="search-input">
                  <Icon name="search" size={19} />
                  <input
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                    placeholder="매장 또는 메뉴를 검색하세요"
                  />
                </label>
              </div>
              <div className="filter-row">
                {["전체", "샌드위치", "요거트", "찜한 메뉴"].map((item) => (
                  <button
                    className={`filter-chip ${category === item ? "selected" : ""}`}
                    onClick={() => setCategory(item)}
                    key={item}
                  >
                    {item}
                  </button>
                ))}
                <span>내 출근길에서 가까운 순</span>
              </div>
              <div className="meal-grid explore-meals">
                {meals
                  .filter(
                    (meal) =>
                      (category === "전체" ||
                        category === meal.category ||
                        (category === "찜한 메뉴" && favorites.includes(meal.id))) &&
                      `${meal.name}${meal.shop}`.includes(search),
                  )
                  .map((meal) => (
                    <MealCard key={meal.id} meal={meal} />
                  ))}
              </div>
              {!meals.some(
                (meal) =>
                  (category === "전체" ||
                    category === meal.category ||
                    (category === "찜한 메뉴" && favorites.includes(meal.id))) &&
                  `${meal.name}${meal.shop}`.includes(search),
              ) && (
                <div className="empty-state">
                  <Icon name="search" size={36} />
                  <h3>아직 표시할 메뉴가 없어요</h3>
                  <p>다른 검색어로 찾거나 마음에 드는 메뉴를 찜해 보세요.</p>
                </div>
              )}
              <div className="demo-info">
                <Icon name="help" size={16} /> 여의도 출근길을 기준으로 구성한 샘플 매장입니다.
              </div>
            </>
          )}
          {page === "나의 루틴" && (
            <>
              <div className="routine-banner">
                <span className="round-icon">
                  <Icon name="sun" size={32} />
                </span>
                <div>
                  <span className="eyebrow">MY MORNING ROUTINE</span>
                  <h2>일주일에 {days.length}번, 나를 챙기는 약속</h2>
                  <p>
                    {diet} · {time} 픽업 · 주간 예상 금액{" "}
                    {money(days.reduce((sum, day) => sum + meals[routineMeals[day]].price, 0))}원
                  </p>
                </div>
                <button className="primary-button" onClick={() => setModal("routine")}>
                  내 취향 설정 <Icon name="settings" size={17} />
                </button>
              </div>
              <WeekRoutine expanded />
              <div className="routine-explanation">
                <Icon name="bell" size={22} />
                <div>
                  <h3>픽업 7분 전, 아침을 알려드릴게요</h3>
                  <p>
                    이 프로토타입에서는 루틴을 설정하고, 오늘의 모닝에서 직접 주문할 수 있어요. 자동
                    주문이나 실제 알림은 전송되지 않아요.
                  </p>
                </div>
              </div>
            </>
          )}
          {page === "챌린지 & 리워드" && (
            <>
              <div className="rewards-overview">
                <div className="points-card">
                  <span>지수님의 모닝 포인트</span>
                  <h2>
                    {money(2400 + (stamps === 3 && coupon ? 1000 : 0))}
                    <small>P</small>
                  </h2>
                  <p>든든한 아침을 더 기분 좋게 만드는 혜택</p>
                  <Icon name="gift" size={96} />
                </div>
                <RewardPanel />
              </div>
              <section className="panel reward-details">
                <div className="section-heading">
                  <h2>이번 주 모닝 챌린지</h2>
                  <span className="pill">6.16 – 6.20</span>
                </div>
                <h3>세 번의 아침, 하나의 좋은 습관</h3>
                <p>이번 주 아침을 3번 픽업하면 1,000P를 선물해요.</p>
                <button
                  className={stamps === 3 && !coupon ? "primary-button" : "secondary-button"}
                  disabled={stamps < 3 || coupon}
                  onClick={() => {
                    setCoupon(true);
                    notify("챌린지 보상 1,000P를 받았어요!");
                  }}
                >
                  {coupon
                    ? "보상 받기 완료"
                    : stamps === 3
                      ? "1,000P 보상 받기"
                      : "아침 한 번 더 먹고 보상받기"}
                </button>
                <small className="demo-info">
                  데모에서 주문 후 픽업을 완료하면 챌린지를 달성할 수 있어요.
                </small>
              </section>
            </>
          )}
          {page === "주문 내역" && (
            <section className="panel order-history">
              {history.length === 0 ? (
                <div className="empty-state">
                  <Icon name="bag" size={40} />
                  <h3>첫 번째 모닝을 기다리고 있어요</h3>
                  <p>가는 길에 픽업할 든든한 아침을 골라보세요.</p>
                  <button className="primary-button" onClick={() => goTo("출근길 매장")}>
                    아침 메뉴 둘러보기 <Icon name="arrow" size={16} />
                  </button>
                </div>
              ) : (
                history.map((item) => (
                  <article className="history-row" key={item.number}>
                    <img src={item.meal.image} alt={item.meal.name} />
                    <div>
                      <span className={`status ${item.picked ? "complete" : ""}`}>
                        {item.picked ? "픽업 완료" : "준비 중"}
                      </span>
                      <h3>{item.meal.name}</h3>
                      <p>
                        {item.meal.shop} · {item.time} · {item.number}
                      </p>
                      <strong>{money(item.meal.price)}원</strong>
                    </div>
                    <button className="secondary-button" onClick={() => openOrder(item.meal)}>
                      다시 주문
                    </button>
                  </article>
                ))
              )}
            </section>
          )}
        </main>
        <footer>
          <span>© 2025 morning morning</span>
          <span>당신의 아침을 응원해요.</span>
          <span>서비스 프로토타입 · 실제 결제 없음</span>
        </footer>
      </div>

      {modal === "order" && (
        <Modal title="든든한 아침 주문하기" onClose={() => setModal(null)}>
          {order && !order.picked ? (
            <div className="modal-body">
              <div className="info-box">
                <Icon name="bag" />
                <span>
                  아직 픽업하지 않은 주문이 있어요.
                  <br />
                  기존 주문을 픽업한 후 새 아침을 주문해 주세요.
                </span>
              </div>
              <button
                className="primary-button full-width"
                onClick={() => {
                  setPage("오늘의 모닝");
                  setModal(null);
                }}
              >
                진행 중인 주문 확인하기
              </button>
            </div>
          ) : (
            <>
              <div className="order-meal">
                <img src={selectedMeal.image} alt={selectedMeal.name} />
                <div>
                  <span>{selectedMeal.shop}</span>
                  <h3>{selectedMeal.name}</h3>
                  <strong>{money(selectedMeal.price)}원</strong>
                </div>
              </div>
              <div className="modal-body">
                <label className="field-label">
                  음료 선택
                  <select value={drink} onChange={(e) => setDrink(e.target.value)}>
                    <option>아이스 아메리카노</option>
                    <option>따뜻한 아메리카노</option>
                    <option>물로 변경</option>
                  </select>
                </label>
                <label className="field-label">
                  픽업 시간
                  <select value={time} onChange={(e) => setTime(e.target.value)}>
                    {["08:20", "08:30", "08:40", "08:50", "09:00"].map((t) => (
                      <option key={t}>{t}</option>
                    ))}
                  </select>
                </label>
                <div className="info-box">
                  <Icon name="clock" size={19} />
                  <span>
                    음료와 식사를 함께 준비해요.
                    <br />
                    <strong>{time}에 도착해서 픽업 번호만 보여주세요.</strong>
                  </span>
                </div>
                <div className="checkout-total">
                  <span>총 결제 금액</span>
                  <strong>{money(selectedMeal.price)}원</strong>
                </div>
                <button className="primary-button full-width" onClick={submitOrder}>
                  {money(selectedMeal.price)}원 데모 주문하기 <Icon name="arrow" size={17} />
                </button>
                <p className="modal-disclaimer">
                  실제 결제나 매장 주문이 발생하지 않는 체험입니다.
                  <br />
                  주문과 설정은 현재 접속 중에만 유지됩니다.
                </p>
              </div>
            </>
          )}
        </Modal>
      )}
      {modal === "route" && (
        <Modal title="나의 출근길 설정" onClose={() => setModal(null)}>
          <form
            className="modal-body"
            onSubmit={(e) => {
              e.preventDefault();
              setStart(routeDraft.start.trim());
              setDestination(routeDraft.destination.trim());
              setModal(null);
              notify("나의 출근길을 변경했어요.");
            }}
          >
            <p className="modal-description">매일 걷는 길을 알려주세요. 가는 길에 아침을 챙겨요.</p>
            <label className="field-label">
              출발 장소
              <input
                required
                value={routeDraft.start}
                onChange={(e) => setRouteDraft((v) => ({ ...v, start: e.target.value }))}
                placeholder="예: 여의도역 3번 출구"
              />
            </label>
            <label className="field-label">
              도착 장소
              <input
                required
                value={routeDraft.destination}
                onChange={(e) => setRouteDraft((v) => ({ ...v, destination: e.target.value }))}
                placeholder="예: 우리 회사"
              />
            </label>
            <div className="info-box">
              <Icon name="pin" size={18} />
              <span>
                프로토타입에서는 장소 이름을 변경할 수 있어요. 실제 지도 검색·경로 계산은 지원하지
                않아요.
              </span>
            </div>
            <button type="submit" className="primary-button full-width">
              출근길 저장하기 <Icon name="check" size={17} />
            </button>
          </form>
        </Modal>
      )}
      {modal === "routine" && (
        <Modal title="나의 아침 루틴 만들기" onClose={() => setModal(null)}>
          <div className="modal-body">
            <label className="field-label">
              어떤 아침을 원하세요?
              <select value={diet} onChange={(e) => setDiet(e.target.value)}>
                <option>균형 잡힌 식사</option>
                <option>가볍게 저칼로리</option>
                <option>든든하게 고단백</option>
              </select>
            </label>
            <div className="field-label">
              아침을 챙길 요일
              <div className="day-select">
                {["월", "화", "수", "목", "금"].map((day, i) => (
                  <button
                    key={day}
                    className={days.includes(i) ? "selected" : ""}
                    onClick={() => {
                      setDays((v) => (v.includes(i) ? v.filter((d) => d !== i) : [...v, i].sort()));
                      setEditingDay(i);
                    }}
                  >
                    {day}
                    {days.includes(i) && <Icon name="check" size={12} />}
                  </button>
                ))}
              </div>
            </div>
            <label className="field-label">
              메뉴를 바꿀 요일
              <select value={editingDay} onChange={(e) => setEditingDay(Number(e.target.value))}>
                {["월요일", "화요일", "수요일", "목요일", "금요일"].map((day, i) => (
                  <option key={day} value={i}>
                    {day}
                  </option>
                ))}
              </select>
            </label>
            <label className="field-label">
              아침 메뉴
              <select
                value={routineMeals[editingDay]}
                onChange={(e) => {
                  const next = [...routineMeals];
                  next[editingDay] = Number(e.target.value);
                  setRoutineMeals(next);
                }}
              >
                {meals.map((meal, i) => (
                  <option value={i} key={meal.id}>
                    {meal.name} · {money(meal.price)}원
                  </option>
                ))}
              </select>
            </label>
            <label className="field-label">
              픽업 시간
              <select value={time} onChange={(e) => setTime(e.target.value)}>
                {["08:20", "08:30", "08:40", "08:50", "09:00"].map((t) => (
                  <option key={t}>{t}</option>
                ))}
              </select>
            </label>
            <button
              className="primary-button full-width"
              onClick={() => {
                setModal(null);
                notify("나만의 아침 루틴이 설정되었어요.");
              }}
            >
              루틴 설정 완료 <Icon name="check" size={17} />
            </button>
            <p className="modal-disclaimer">루틴 설정은 자동 주문으로 이어지지 않아요.</p>
          </div>
        </Modal>
      )}
      {modal === "reward" && (
        <Modal title="매일의 아침, 모닝패스" onClose={() => setModal(null)}>
          <div className="modal-body pass-modal">
            <span className="round-icon">
              <Icon name="sun" size={36} />
            </span>
            <h2>좋은 습관에, 좋은 혜택을.</h2>
            <p>월 9,900원으로 제휴 매장 아침 세트 15% 할인</p>
            <ul>
              <li>
                <Icon name="check" size={18} /> 출근길 제휴 매장 아침 메뉴 할인
              </li>
              <li>
                <Icon name="check" size={18} /> 나만의 취향을 담은 주간 루틴
              </li>
              <li>
                <Icon name="check" size={18} /> 모닝 챌린지 추가 리워드
              </li>
            </ul>
            <div className="info-box">
              모닝패스는 준비 중이에요. 현재 메뉴에는 체험용 할인 가격이 적용되어 있으며, 구독
              결제는 발생하지 않아요.
            </div>
            <button className="primary-button full-width" onClick={() => setModal(null)}>
              확인했어요
            </button>
          </div>
        </Modal>
      )}
      {modal === "help" && (
        <Modal title="모닝모닝 이용 가이드" onClose={() => setModal(null)}>
          <div className="modal-body guide">
            {[
              {
                icon: "route",
                title: "매일 걷는 출근길을 설정해요",
                text: "내 동선에서 벗어나지 않는 가까운 매장을 찾아요.",
              },
              {
                icon: "coffee",
                title: "내 취향에 맞는 아침을 골라요",
                text: "마음에 드는 메뉴와 음료, 픽업 시간을 선택해요.",
              },
              {
                icon: "bag",
                title: "기다리지 않고 픽업해요",
                text: "픽업 번호를 확인하고 픽업 완료를 눌러주세요.",
              },
              {
                icon: "gift",
                title: "아침 습관을 리워드로 돌려받아요",
                text: "주 3회 아침을 챙기면 챌린지 보상을 받아요.",
              },
            ].map((step, i) => (
              <div className="guide-step" key={step.title}>
                <span className="round-icon">
                  <Icon name={step.icon as IconName} size={22} />
                </span>
                <div>
                  <h3>
                    {i + 1}. {step.title}
                  </h3>
                  <p>{step.text}</p>
                </div>
              </div>
            ))}
            <p className="modal-disclaimer">
              본 서비스는 데모입니다. 실제 GPS·결제·매장 연동은 없으며,
              <br />
              새로고침하면 체험 데이터가 초기화됩니다.
            </p>
          </div>
        </Modal>
      )}
      {modal === "notifications" && (
        <Modal title="나의 모닝 알림" onClose={() => setModal(null)}>
          <div className="modal-body">
            <div className="notification-entry">
              <span className="round-icon">
                <Icon name="sun" size={22} />
              </span>
              <div>
                <h3>
                  {order
                    ? order.picked
                      ? "오늘도 나를 챙긴 아침, 멋져요!"
                      : "매장에서 아침을 준비하고 있어요"
                    : "좋은 아침이에요, 지수님"}
                </h3>
                <p>
                  {order
                    ? order.picked
                      ? "스탬프가 적립되었어요. 리워드를 확인해 보세요."
                      : `${order.time}에 ${order.meal.shop}에서 만나요.`
                    : "오늘의 아침 메뉴가 준비되어 있어요. 든든한 하루를 시작해 보세요."}
                </p>
                <small>방금 전 · 데모 알림</small>
              </div>
            </div>
          </div>
        </Modal>
      )}
      {toast && (
        <div className="toast" role="status">
          <span>
            <Icon name="check" size={16} />
          </span>
          {toast}
          <button onClick={() => setToast("")} aria-label="메시지 닫기">
            <Icon name="close" size={16} />
          </button>
        </div>
      )}
    </div>
  );
}
