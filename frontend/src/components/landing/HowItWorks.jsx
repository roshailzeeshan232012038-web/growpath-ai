import { useEffect, useRef, useState } from "react";
import { HOW_STEPS } from "../../landingContent";

// Should every step simply be shown straight away (no animation)?
function showAllAtOnce() {
  return (
    typeof window.IntersectionObserver === "undefined" ||
    window.matchMedia("(prefers-reduced-motion: reduce)").matches
  );
}

// The 4 "How it works" steps. Each step lights up when it scrolls into view.
// IntersectionObserver is built into the browser: it tells us when an element becomes visible.
function HowItWorks() {
  const [lit, setLit] = useState(() => (showAllAtOnce() ? HOW_STEPS.map(() => true) : HOW_STEPS.map(() => false)));
  const stepRefs = useRef([]);

  useEffect(() => {
    if (showAllAtOnce()) return;

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            const i = Number(entry.target.dataset.index);
            setLit((old) => old.map((value, j) => (j === i ? true : value)));
            observer.unobserve(entry.target); // once lit, it stays lit
          }
        });
      },
      { threshold: 0.6 }
    );

    stepRefs.current.forEach((el) => el && observer.observe(el));
    return () => observer.disconnect();
  }, []);

  return (
    <ol className="landing-steps">
      {HOW_STEPS.map((step, i) => (
        <li
          key={step.title}
          ref={(el) => (stepRefs.current[i] = el)}
          data-index={i}
          className={`landing-step ${lit[i] ? "is-lit" : ""}`}
          style={{ transitionDelay: `${i * 150}ms` }}
        >
          <span className="landing-step-number" aria-hidden="true">{i + 1}</span>
          <span className="landing-step-icon" aria-hidden="true">{step.icon}</span>
          <h3>
            <span className="visually-hidden">Step {i + 1}: </span>
            {step.title}
          </h3>
          <p>{step.text}</p>
        </li>
      ))}
    </ol>
  );
}

export default HowItWorks;
