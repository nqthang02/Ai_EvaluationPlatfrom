// Lucian UX/UI Prompt #039 · MIT License (c) 2026 Seokwoooo · https://lucianlabs.dev/uxui-prompt/#039
import { useLayoutEffect, useRef } from "react";

export default function SlidingTabs({ tabs, activeValue, onChange, ariaLabel }) {
  const listRef = useRef(null);
  const pillRef = useRef(null);
  const tabRefs = useRef([]);
  const hasMeasuredRef = useRef(false);

  const activeIndex = Math.max(
    0,
    tabs.findIndex((tab) => tab.value === activeValue),
  );

  useLayoutEffect(() => {
    const pill = pillRef.current;
    const activeEl = tabRefs.current[activeIndex];
    if (!pill || !activeEl) return;

    const animate = hasMeasuredRef.current;
    if (!animate) pill.style.transition = "none";
    pill.style.setProperty("--x", `${activeEl.offsetLeft}px`);
    pill.style.setProperty("--w", `${activeEl.offsetWidth}px`);
    if (!animate) {
      void pill.offsetWidth;
      pill.style.transition = "";
      hasMeasuredRef.current = true;
    }
  }, [activeIndex, tabs.length]);

  function handleKeyDown(event, index) {
    const delta = event.key === "ArrowRight" ? 1 : event.key === "ArrowLeft" ? -1 : 0;
    if (!delta) return;
    event.preventDefault();
    const nextIndex = (index + delta + tabs.length) % tabs.length;
    onChange(tabs[nextIndex].value);
    tabRefs.current[nextIndex]?.focus();
  }

  return (
    <div ref={listRef} className="ux u039-tabs tabs" role="tablist" aria-label={ariaLabel}>
      <span ref={pillRef} className="u039-pill" aria-hidden="true" />
      {tabs.map((tab, index) => {
        const selected = tab.value === activeValue;
        return (
          <button
            key={tab.value}
            ref={(el) => {
              tabRefs.current[index] = el;
            }}
            type="button"
            role="tab"
            className="u039-tab"
            aria-selected={selected}
            tabIndex={selected ? 0 : -1}
            onClick={() => onChange(tab.value)}
            onKeyDown={(event) => handleKeyDown(event, index)}
          >
            {tab.label}
          </button>
        );
      })}
    </div>
  );
}
