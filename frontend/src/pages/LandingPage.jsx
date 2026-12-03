import { Link } from "react-router-dom";
import FlipCard from "../components/landing/FlipCard";
import HowItWorks from "../components/landing/HowItWorks";
import Sprout from "../components/landing/Sprout";
import TryQuestion from "../components/landing/TryQuestion";
import { FOR_PARENTS, FOR_STUDENTS, MISSION, SUBLINE, TAGLINE, VISION } from "../landingContent";
import "../landing.css";

// The public home page that visitors see before they log in.
function LandingPage() {
  return (
    <div className="landing">
      {/* ---------- Navbar ---------- */}
      <header className="landing-nav">
        <Link to="/" className="landing-logo">🌱 GrowPath AI</Link>
        <nav className="landing-nav-buttons" aria-label="Account">
          <Link to="/login" className="landing-btn landing-btn-outline landing-btn-small">Log in</Link>
          <Link to="/register" className="landing-btn landing-btn-orange landing-btn-small">Register</Link>
        </nav>
      </header>

      <main>
        {/* ---------- Hero ---------- */}
        <section className="landing-hero">
          <div className="landing-hero-text">
            <h1>{TAGLINE}</h1>
            <p className="landing-subline">{SUBLINE}</p>
            <div className="landing-hero-buttons">
              <Link to="/register" className="landing-btn landing-btn-orange landing-btn-big">Register for free 🎒</Link>
              <Link to="/login" className="landing-btn landing-btn-green landing-btn-big">Log in</Link>
            </div>
          </div>
          <Sprout />
        </section>

        {/* ---------- Try a question ---------- */}
        <section className="landing-section landing-section-yellow" aria-labelledby="try-title">
          <h2 id="try-title">🧩 Try a question!</h2>
          <p className="landing-section-intro">No sign-up needed. Can you get it right?</p>
          <TryQuestion />
        </section>

        {/* ---------- How it works ---------- */}
        <section className="landing-section" aria-labelledby="how-title">
          <h2 id="how-title">🔢 How it works</h2>
          <HowItWorks />
        </section>

        {/* ---------- Vision & Mission ---------- */}
        <section className="landing-section landing-section-blue" aria-labelledby="vision-title">
          <h2 id="vision-title">🌈 Our Vision &amp; Mission</h2>
          <p className="landing-section-intro">Tap a card to flip it!</p>
          <div className="landing-flip-grid">
            <FlipCard icon={VISION.icon} title={VISION.title} colour="green">
              <p>{VISION.text}</p>
            </FlipCard>
            <FlipCard icon={MISSION.icon} title={MISSION.title} colour="orange">
              <p>{MISSION.text}</p>
            </FlipCard>
          </div>
        </section>

        {/* ---------- For Students / For Parents ---------- */}
        <section className="landing-section" aria-labelledby="who-title">
          <h2 id="who-title">🤝 Made for students and parents</h2>
          <p className="landing-section-intro">Tap a card to flip it!</p>
          <div className="landing-flip-grid">
            <FlipCard icon={FOR_STUDENTS.icon} title={FOR_STUDENTS.title} colour="yellow">
              <ul>{FOR_STUDENTS.points.map((p) => <li key={p}>{p}</li>)}</ul>
            </FlipCard>
            <FlipCard icon={FOR_PARENTS.icon} title={FOR_PARENTS.title} colour="blue">
              <ul>{FOR_PARENTS.points.map((p) => <li key={p}>{p}</li>)}</ul>
            </FlipCard>
          </div>
          <div className="landing-cta">
            <Link to="/register" className="landing-btn landing-btn-orange landing-btn-big">Start growing today 🌱</Link>
          </div>
        </section>
      </main>

      {/* ---------- Footer ---------- */}
      <footer className="landing-footer">
        <p className="landing-footer-logo">🌱 GrowPath AI</p>
        <p>Pakistan Global Institute · Department of Computer Science</p>
        <p>Final Year Project: GrowPath AI</p>
        <p>Developed by: Roshail Zeeshan</p>
        <p>© 2026</p>
      </footer>
    </div>
  );
}

export default LandingPage;
