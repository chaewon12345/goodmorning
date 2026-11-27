import { useState } from "react";
import App from "./App";
import IosApp from "./IosApp";
import "./ios.css";
import MorningAgent from "./MorningAgent";

export default function Experience() {
  const [showOriginal, setShowOriginal] = useState(false);
  const [version, setVersion] = useState(
    new URLSearchParams(window.location.search).get("view") === "web" ? "web" : "ios",
  );
  function changeVersion(next: string) {
    setVersion(next);
    const url = new URL(window.location.href);
    url.searchParams.set("view", next);
    window.history.replaceState(null, "", url);
  }
  return (
    <>
      <div className="version-picker" aria-label="프로토타입 버전 선택" style={{display:showOriginal ? undefined : "none"}}>
        <span>PROTOTYPE</span>
        <button aria-pressed={version === "web"} onClick={() => changeVersion("web")}>
          웹 대시보드
        </button>
        <button aria-pressed={version === "ios"} onClick={() => changeVersion("ios")}>
          <svg width="13" height="16" viewBox="0 0 16 20" fill="none" aria-hidden="true">
            <rect
              x="3"
              y="1"
              width="10"
              height="18"
              rx="2.5"
              stroke="currentColor"
              strokeWidth="1.4"
            />
            <path d="M6 3h4M6 17h4" stroke="currentColor" strokeLinecap="round" />
          </svg>{" "}
          iOS 앱
        </button>
      </div>
      <div hidden={!showOriginal || version !== "web"}>
        <App />
      </div>
      <div hidden={!showOriginal || version !== "ios"}>
        <IosApp />
      </div>
      <MorningAgent onOriginalChange={setShowOriginal} />
    </>
  );
}
