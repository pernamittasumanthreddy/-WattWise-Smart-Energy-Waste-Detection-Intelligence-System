import React, { useRef, useState } from "react";
import { Link } from "react-router-dom";
import { motion, useScroll, useTransform, AnimatePresence } from "framer-motion";
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  BarChart3,
  Building2,
  CheckCircle2,
  ChevronDown,
  Cpu,
  DollarSign,
  FileBarChart2,
  Leaf,
  Lightbulb,
  Menu,
  ShieldCheck,
  Sparkles,
  TrendingUp,
  Upload,
  Wrench,
  X,
  Zap,
} from "lucide-react";
import {
  Area,
  AreaChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import heroBuilding from "@/assets/hero-building.jpg";
import { Logo } from "@/components/ui";
import { fadeUp, staggerContainer } from "@/animations/variants";

const ILLUSTRATIVE_SERIES = [
  { label: "00:00", actual: 18, expected: 15 },
  { label: "04:00", actual: 34, expected: 14 },
  { label: "08:00", actual: 46, expected: 44 },
  { label: "12:00", actual: 64, expected: 58 },
  { label: "16:00", actual: 71, expected: 62 },
  { label: "20:00", actual: 48, expected: 32 },
  { label: "23:00", actual: 26, expected: 18 },
];

const FAQS = [
  {
    q: "Does WattWise require any paid external AI or weather APIs?",
    a: "No. Anomaly detection (Isolation Forest), consumption forecasting (Linear Regression, Random Forest, Gradient Boosting), tariff cost calculation, and PDF/CSV/Excel report generation run completely locally on your backend.",
  },
  {
    q: "How does Isolation Forest explain flagged anomalies?",
    a: "Isolation Forest surfaces multivariate outliers by score. WattWise adds diagnostic contributing indicators—such as deviation from the trailing 24-interval rolling average, overnight/off-hours timing, and standardized z-score—so engineers know where to inspect without claiming causal proof.",
  },
  {
    q: "How do you prevent data leakage in energy forecasting?",
    a: "All regression models use strict chronological 80/20 train/test splits and past-only lag features. Future readings never enter training features, and every model logs MAE, RMSE, R², and version metadata.",
  },
  {
    q: "What file formats can we import for historical consumption?",
    a: "You can upload CSV and Excel (.xlsx / .xls) files with timestamp and kWh columns (plus optional voltage, current, power, power factor, floor, zone, equipment, and operating state). Every import runs validation and duplicate detection with row-level error reporting.",
  },
  {
    q: "How is multi-organization data kept isolated?",
    a: "Every query is scoped by organization membership using role-based access control across five roles: Super Administrator, Organization Administrator, Facility Manager, Energy Analyst, and Building Operator.",
  },
];

const PARTICLES = [
  { left: "12%", top: "24%", delay: 0, dur: 6 },
  { left: "26%", top: "68%", delay: 1.2, dur: 7 },
  { left: "44%", top: "18%", delay: 0.6, dur: 5.5 },
  { left: "66%", top: "74%", delay: 1.8, dur: 6.5 },
  { left: "82%", top: "32%", delay: 0.9, dur: 7.2 },
  { left: "90%", top: "60%", delay: 2.1, dur: 5.8 },
];

export const LandingPage: React.FC = () => {
  const heroRef = useRef<HTMLDivElement>(null);
  const { scrollYProgress } = useScroll({
    target: heroRef,
    offset: ["start start", "end start"],
  });
  const bgY = useTransform(scrollYProgress, [0, 1], ["0%", "18%"]);
  const [navOpen, setNavOpen] = useState(false);
  const [openFaq, setOpenFaq] = useState<number | null>(0);

  return (
    <div className="min-h-screen bg-ivory-100 text-charcoal-900 overflow-x-hidden">
      {/* Top Navbar */}
      <motion.header
        initial={{ y: -20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.5 }}
        className="fixed top-0 inset-x-0 z-50 bg-forest-950/75 backdrop-blur-md border-b border-ivory-50/10"
      >
        <div className="max-w-7xl mx-auto px-5 sm:px-8 h-16 flex items-center justify-between">
          <Link to="/">
            <Logo dark />
          </Link>
          <nav className="hidden md:flex items-center gap-7 text-sm text-ivory-50/80">
            <a href="#problem" className="hover:text-limeaccent-400 transition">Problem</a>
            <a href="#how-it-works" className="hover:text-limeaccent-400 transition">How it Works</a>
            <a href="#capabilities" className="hover:text-limeaccent-400 transition">Capabilities</a>
            <a href="#faq" className="hover:text-limeaccent-400 transition">FAQ</a>
          </nav>
          <div className="hidden md:flex items-center gap-3">
            <Link to="/login" className="text-sm font-medium text-ivory-50/90 hover:text-limeaccent-400 px-3 py-1.5 transition">
              Sign in
            </Link>
            <Link
              to="/register"
              className="inline-flex items-center gap-1.5 rounded-xl bg-limeaccent-400 px-4 py-2 text-sm font-semibold text-forest-950 hover:bg-limeaccent-300 transition shadow-lime"
            >
              Get Started <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
          <button
            onClick={() => setNavOpen((v) => !v)}
            className="md:hidden text-ivory-50 p-2 rounded-lg hover:bg-forest-800"
            aria-label="Toggle navigation"
          >
            {navOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
        </div>
        <AnimatePresence>
          {navOpen && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: "auto" }}
              exit={{ opacity: 0, height: 0 }}
              className="md:hidden bg-forest-900 border-t border-forest-800 px-6 py-4 space-y-3 text-ivory-50"
            >
              <a href="#problem" onClick={() => setNavOpen(false)} className="block py-1 text-sm">Problem</a>
              <a href="#how-it-works" onClick={() => setNavOpen(false)} className="block py-1 text-sm">How it Works</a>
              <a href="#capabilities" onClick={() => setNavOpen(false)} className="block py-1 text-sm">Capabilities</a>
              <a href="#faq" onClick={() => setNavOpen(false)} className="block py-1 text-sm">FAQ</a>
              <div className="pt-2 flex gap-2">
                <Link to="/login" className="flex-1 text-center rounded-xl border border-sage-400/40 py-2 text-sm">Sign in</Link>
                <Link to="/register" className="flex-1 text-center rounded-xl bg-limeaccent-400 text-forest-950 font-semibold py-2 text-sm">Get Started</Link>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </motion.header>

      {/* 1. HERO SECTION */}
      <section ref={heroRef} className="relative min-h-[100svh] flex items-center pt-16 overflow-hidden bg-forest-950">
        {/* Local hero image with subtle parallax */}
        <motion.div style={{ y: bgY }} className="absolute inset-0">
          <motion.img
            src={heroBuilding}
            alt="Modern sustainable commercial building with integrated solar photovoltaic facade"
            initial={{ scale: 1.08, opacity: 0.3 }}
            animate={{ scale: 1.02, opacity: 1 }}
            transition={{ duration: 1.2, ease: [0.22, 1, 0.36, 1] }}
            className="w-full h-full object-cover object-center"
          />
          <div className="absolute inset-0 bg-gradient-to-r from-forest-950/95 via-forest-950/82 to-forest-900/45" />
          <div className="absolute inset-0 bg-gradient-to-t from-forest-950 via-transparent to-forest-950/35" />
        </motion.div>

        {/* Floating subtle energy particles */}
        <div className="absolute inset-0 pointer-events-none overflow-hidden">
          {PARTICLES.map((p, i) => (
            <motion.span
              key={i}
              style={{ left: p.left, top: p.top }}
              animate={{ y: [0, -20, 0], opacity: [0.25, 0.85, 0.25] }}
              transition={{ duration: p.dur, delay: p.delay, repeat: Infinity, ease: "easeInOut" }}
              className="absolute h-2 w-2 rounded-full bg-limeaccent-400 shadow-[0_0_16px_rgba(184,242,90,0.85)]"
            />
          ))}
        </div>

        <div className="relative z-10 max-w-7xl mx-auto px-5 sm:px-8 py-16 grid lg:grid-cols-12 gap-12 items-center w-full">
          <motion.div
            variants={staggerContainer}
            initial="hidden"
            animate="visible"
            className="lg:col-span-7 text-ivory-50"
          >
            <motion.div variants={fadeUp} className="inline-flex items-center gap-2 rounded-full bg-forest-800/80 border border-limeaccent-400/35 px-3.5 py-1.5 text-xs font-medium text-limeaccent-300 backdrop-blur-sm mb-6">
              <span className="h-2 w-2 rounded-full bg-limeaccent-400 animate-pulse" />
              Intelligent energy. Lower waste. Smarter buildings.
            </motion.div>
            <motion.h1
              variants={fadeUp}
              className="font-display text-4xl sm:text-6xl lg:text-[64px] font-bold tracking-tight leading-[1.05]"
            >
              Make Every{" "}
              <span className="text-limeaccent-400">Watt</span> Count.
            </motion.h1>
            <motion.p
              variants={fadeUp}
              className="mt-6 text-base sm:text-lg text-ivory-100/85 max-w-xl leading-relaxed"
            >
              Detect hidden energy waste, predict consumption, and make smarter decisions for every building with intelligent energy analytics.
            </motion.p>
            <motion.div variants={fadeUp} className="mt-8 flex flex-wrap gap-3.5">
              <Link
                to="/login"
                className="inline-flex items-center gap-2 rounded-xl bg-limeaccent-400 px-6 py-3.5 text-sm font-semibold text-forest-950 hover:bg-limeaccent-300 transition shadow-lime active:scale-[0.98]"
              >
                Explore Platform <ArrowRight className="w-4 h-4" />
              </Link>
              <a
                href="#capabilities"
                className="inline-flex items-center gap-2 rounded-xl bg-ivory-50/10 border border-ivory-50/25 px-6 py-3.5 text-sm font-medium text-ivory-50 hover:bg-ivory-50/20 backdrop-blur-sm transition"
              >
                View Capabilities
              </a>
            </motion.div>

            {/* Key platform pillars */}
            <motion.div variants={fadeUp} className="mt-12 grid grid-cols-3 gap-4 max-w-lg border-t border-ivory-50/15 pt-6">
              {[
                { label: "ML Engines", value: "4", sub: "IF · LR · RF · GBR" },
                { label: "Core Modules", value: "15", sub: "End-to-end" },
                { label: "External Paid APIs", value: "0", sub: "100% self-hosted" },
              ].map((stat) => (
                <div key={stat.label}>
                  <p className="font-display text-2xl sm:text-3xl font-bold text-limeaccent-400 tabular-nums">{stat.value}</p>
                  <p className="text-xs font-medium text-ivory-50 mt-0.5">{stat.label}</p>
                  <p className="text-[11px] text-sage-300">{stat.sub}</p>
                </div>
              ))}
            </motion.div>
          </motion.div>

          {/* Animated floating load curve card */}
          <motion.div
            initial={{ opacity: 0, x: 28 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.9, delay: 0.35, ease: [0.22, 1, 0.36, 1] }}
            className="lg:col-span-5 hidden lg:block"
          >
            <div className="rounded-3xl bg-forest-950/75 backdrop-blur-xl border border-ivory-50/15 p-6 shadow-elevated text-ivory-50">
              <div className="flex items-center justify-between mb-4">
                <div>
                  <p className="text-xs uppercase tracking-wider text-sage-300">Illustrative Load Profile</p>
                  <p className="font-display text-lg font-semibold">Actual vs Expected kWh</p>
                </div>
                <span className="inline-flex items-center gap-1 rounded-full bg-amber-500/20 border border-amber-400/40 px-2.5 py-1 text-[11px] text-amber-200">
                  <AlertTriangle className="w-3 h-3" /> Off-hours spike
                </span>
              </div>
              <div className="h-52 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={ILLUSTRATIVE_SERIES}>
                    <defs>
                      <linearGradient id="heroLime" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#B8F25A" stopOpacity={0.5} />
                        <stop offset="95%" stopColor="#B8F25A" stopOpacity={0} />
                      </linearGradient>
                    </defs>
                    <XAxis dataKey="label" stroke="#8CA391" fontSize={11} tickLine={false} axisLine={false} />
                    <YAxis stroke="#8CA391" fontSize={11} tickLine={false} axisLine={false} width={30} />
                    <Tooltip
                      contentStyle={{ background: "#0D261D", border: "1px solid #245E4A", borderRadius: 12, color: "#F6F4EC", fontSize: 12 }}
                    />
                    <Area type="monotone" dataKey="expected" stroke="#8CA391" strokeDasharray="4 4" strokeWidth={2} fill="transparent" name="Baseline kWh" />
                    <Area type="monotone" dataKey="actual" stroke="#B8F25A" strokeWidth={2.5} fill="url(#heroLime)" name="Observed kWh" />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
              <p className="mt-3 text-[11px] text-sage-300 flex items-center gap-1.5">
                <Sparkles className="w-3.5 h-3.5 text-limeaccent-400" />
                Illustrative preview. Sign in to view live PostgreSQL/SQLite backend telemetry.
              </p>
            </div>
          </motion.div>
        </div>
      </section>

      {/* 2. ENERGY WASTE PROBLEM STATEMENT */}
      <section id="problem" className="py-24 px-5 sm:px-8 max-w-7xl mx-auto">
        <motion.div
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true, amount: 0.25 }}
          variants={staggerContainer}
          className="grid lg:grid-cols-12 gap-12 items-start"
        >
          <motion.div variants={fadeUp} className="lg:col-span-5">
            <p className="text-xs font-semibold uppercase tracking-[0.18em] text-forest-600 mb-3">The Silent Cost</p>
            <h2 className="font-display text-3xl sm:text-4xl font-bold tracking-tight text-forest-900">
              Buildings waste electricity when nobody is watching.
            </h2>
            <p className="mt-4 text-sage-600 leading-relaxed">
              Monthly utility bills reveal the total spend weeks too late. They never tell you which chiller ran overnight, which zone stayed cooled on weekends, or which motor began drifting above its rated draw.
            </p>
          </motion.div>
          <div className="lg:col-span-7 grid sm:grid-cols-2 gap-5">
            {[
              { icon: Activity, title: "After-Hours Base Load", desc: "HVAC systems and lighting left energized outside scheduled operating hours quietly inflate bills every single night." },
              { icon: AlertTriangle, title: "Hidden Spikes & Drift", desc: "Simultaneous equipment startups and fouling coils raise demand charges and wear down critical assets prematurely." },
              { icon: DollarSign, title: "Unchecked Tariff Slabs", desc: "Exceeding tiered slab thresholds turns small kWh overruns into disproportionately expensive billing penalties." },
              { icon: Wrench, title: "Reactive Maintenance", desc: "Without anomaly-to-task workflows, facility teams discover failing appliances only after costly downtime occurs." },
            ].map((item, idx) => (
              <motion.div
                key={item.title}
                variants={fadeUp}
                custom={idx}
                className="rounded-2xl bg-white border border-sage-200 p-6 shadow-soft hover:-translate-y-1 transition-all"
              >
                <div className="h-10 w-10 rounded-xl bg-forest-900 text-limeaccent-400 flex items-center justify-center mb-4">
                  <item.icon className="w-5 h-5" />
                </div>
                <h3 className="font-display font-semibold text-lg text-forest-900">{item.title}</h3>
                <p className="mt-2 text-sm text-sage-600 leading-relaxed">{item.desc}</p>
              </motion.div>
            ))}
          </div>
        </motion.div>
      </section>

      {/* 3. HOW WATTWISE WORKS */}
      <section id="how-it-works" className="py-24 bg-forest-900 text-ivory-50">
        <div className="max-w-7xl mx-auto px-5 sm:px-8">
          <div className="max-w-2xl mb-14">
            <p className="text-xs font-semibold uppercase tracking-[0.18em] text-limeaccent-400 mb-3">End-to-End Pipeline</p>
            <h2 className="font-display text-3xl sm:text-4xl font-bold tracking-tight">How WattWise turns readings into savings</h2>
          </div>
          <div className="grid md:grid-cols-4 gap-6">
            {[
              { step: "01", icon: Upload, title: "Ingest & Validate", desc: "Upload CSV/Excel datasets or log readings manually with automatic deduplication and error reports." },
              { step: "02", icon: AlertTriangle, title: "Detect Anomalies", desc: "Run Isolation Forest over hour, day, operating window, and rolling baseline features." },
              { step: "03", icon: TrendingUp, title: "Forecast Demand", desc: "Benchmark Linear Regression, Random Forest, and Gradient Boosting using chronological splits." },
              { step: "04", icon: Lightbulb, title: "Act & Track", desc: "Convert waste findings into tariff-priced recommendations, maintenance tasks, and downloadable reports." },
            ].map((s, idx) => (
              <motion.div
                key={s.step}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: idx * 0.1 }}
                className="rounded-2xl bg-forest-800/70 border border-forest-700 p-6 hover:border-limeaccent-400/50 transition"
              >
                <div className="flex items-center justify-between mb-5">
                  <span className="font-display text-2xl font-bold text-limeaccent-400">{s.step}</span>
                  <s.icon className="w-5 h-5 text-sage-300" />
                </div>
                <h3 className="font-display font-semibold text-lg">{s.title}</h3>
                <p className="mt-2 text-sm text-sage-200 leading-relaxed">{s.desc}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* 4, 5, 6. INTELLIGENCE PILLARS */}
      <section className="py-24 px-5 sm:px-8 max-w-7xl mx-auto space-y-20">
        {/* Anomaly Detection */}
        <div className="grid lg:grid-cols-2 gap-12 items-center">
          <div>
            <span className="inline-flex items-center gap-1.5 rounded-full bg-sage-100 px-3 py-1 text-xs font-semibold text-forest-800 mb-4">
              <AlertTriangle className="w-3.5 h-3.5" /> Module 6 · Isolation Forest
            </span>
            <h2 className="font-display text-3xl font-bold text-forest-900">Smart Anomaly Detection with honest diagnostic context</h2>
            <p className="mt-4 text-sage-600 leading-relaxed">
              WattWise scores every electricity reading against its building, zone, equipment category, operating hours, and trailing 24-interval rolling baseline. Analysts review, resolve, or mark false positives to continuously sharpen evaluation.
            </p>
            <ul className="mt-6 space-y-2.5 text-sm text-charcoal-800">
              {[
                "Normalized anomaly score & four-tier severity classification",
                "Clear diagnostic contributing indicators (never framed as causal proof)",
                "Distinguishes possible waste requiring inspection from confirmed waste",
              ].map((t) => (
                <li key={t} className="flex items-start gap-2.5">
                  <CheckCircle2 className="w-4 h-4 text-forest-600 mt-0.5 shrink-0" />
                  <span>{t}</span>
                </li>
              ))}
            </ul>
          </div>
          <div className="rounded-3xl bg-white border border-sage-200 p-6 shadow-elevated space-y-3">
            {[
              { sev: "HIGH", title: "Main HVAC Chiller · Off-hours spike", meta: "48.2 kWh vs 14.6 kWh baseline (+230%)", note: "Occurred at 02:00 UTC outside operating window" },
              { sev: "MEDIUM", title: "Workspace North · Weekend load", meta: "29.5 kWh vs 11.2 kWh baseline (+163%)", note: "Weekend usage elevated vs rolling history" },
              { sev: "RESOLVED", title: "Pump Station B · Sudden spike", meta: "37.8 kWh vs 19.4 kWh baseline (+95%)", note: "Closed via Maintenance Task #14" },
            ].map((row) => (
              <div key={row.title} className="rounded-2xl border border-sage-200/80 bg-ivory-50 p-4">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-semibold text-sm text-forest-900">{row.title}</span>
                  <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${row.sev === "HIGH" ? "bg-red-100 text-red-700" : row.sev === "MEDIUM" ? "bg-amber-100 text-amber-800" : "bg-emerald-100 text-emerald-800"}`}>
                    {row.sev}
                  </span>
                </div>
                <p className="mt-1 text-xs font-medium text-forest-700 tabular-nums">{row.meta}</p>
                <p className="mt-1 text-[11px] text-sage-500">Diagnostic context: {row.note}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Consumption Prediction */}
        <div className="grid lg:grid-cols-2 gap-12 items-center">
          <div className="order-2 lg:order-1 rounded-3xl bg-forest-900 text-ivory-50 p-6 shadow-elevated">
            <div className="flex items-center justify-between mb-4">
              <span className="text-xs uppercase tracking-wider text-limeaccent-400 font-semibold">Regression Model Comparison</span>
              <span className="text-[11px] text-sage-300">Time-based 80/20 split</span>
            </div>
            <div className="space-y-3">
              {[
                { name: "Linear Regression Baseline", note: "Fast, interpretable benchmark", width: "68%" },
                { name: "Random Forest Regressor", note: "Captures non-linear schedules", width: "86%" },
                { name: "Gradient Boosting Regressor", note: "Strong sequential residual fit", width: "92%" },
              ].map((m) => (
                <div key={m.name} className="rounded-xl bg-forest-800/80 border border-forest-700 p-4">
                  <div className="flex justify-between text-sm font-medium mb-1.5">
                    <span>{m.name}</span>
                    <span className="text-xs text-limeaccent-400">MAE · RMSE · R²</span>
                  </div>
                  <div className="h-2 rounded-full bg-forest-950 overflow-hidden">
                    <div className="h-full rounded-full bg-limeaccent-400" style={{ width: m.width }} />
                  </div>
                  <p className="mt-1.5 text-[11px] text-sage-300">{m.note}</p>
                </div>
              ))}
            </div>
          </div>
          <div className="order-1 lg:order-2">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-sage-100 px-3 py-1 text-xs font-semibold text-forest-800 mb-4">
              <TrendingUp className="w-3.5 h-3.5" /> Module 7 · Forecasting
            </span>
            <h2 className="font-display text-3xl font-bold text-forest-900">Consumption prediction built with zero data leakage</h2>
            <p className="mt-4 text-sage-600 leading-relaxed">
              WattWise trains Linear Regression, Random Forest, and Gradient Boosting models side-by-side on strictly chronological splits, tracks MAE, RMSE, and R² in a persistent model registry, and forecasts next-day, next-week, and next-month demand.
            </p>
          </div>
        </div>

        {/* Recommendations */}
        <div className="rounded-3xl bg-sage-100 border border-sage-200 p-8 sm:p-12 grid lg:grid-cols-12 gap-8 items-center">
          <div className="lg:col-span-6">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-white px-3 py-1 text-xs font-semibold text-forest-800 mb-4">
              <Lightbulb className="w-3.5 h-3.5" /> Module 9 · Recommendations
            </span>
            <h2 className="font-display text-3xl font-bold text-forest-900">Practical actions priced with your actual electricity tariff</h2>
            <p className="mt-3 text-sage-600">
              Every recommendation shows the exact problem detected, concrete action, estimated kWh and currency savings, priority, difficulty, and explicit calculation assumptions.
            </p>
          </div>
          <div className="lg:col-span-6 grid sm:grid-cols-2 gap-4">
            {[
              "Audit HVAC operating schedules",
              "Weekend occupancy setback mode",
              "Inspect over-drawing chillers",
              "LED & standby plug-load tuning",
            ].map((item) => (
              <div key={item} className="rounded-2xl bg-white border border-sage-200 p-4 flex items-center gap-3 shadow-soft">
                <div className="h-9 w-9 rounded-xl bg-limeaccent-400/30 text-forest-900 flex items-center justify-center shrink-0">
                  <Leaf className="w-4 h-4" />
                </div>
                <span className="text-sm font-medium text-forest-900">{item}</span>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* 7. PLATFORM CAPABILITIES */}
      <section id="capabilities" className="py-24 bg-white border-y border-sage-200">
        <div className="max-w-7xl mx-auto px-5 sm:px-8">
          <div className="text-center max-w-2xl mx-auto mb-14">
            <p className="text-xs font-semibold uppercase tracking-[0.18em] text-forest-600 mb-2">Full-Stack Platform</p>
            <h2 className="font-display text-3xl sm:text-4xl font-bold text-forest-900">Built for every role in building operations</h2>
          </div>
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {[
              { icon: Building2, title: "Multi-Building Hierarchy", desc: "Manage organizations, buildings, floors, zones, rooms, and smart meters with strict tenant isolation." },
              { icon: Cpu, title: "Equipment Intelligence", desc: "Track rated power, operating hours, actual vs expected consumption, and efficiency scores per asset." },
              { icon: DollarSign, title: "Tariff & Slab Cost Engine", desc: "Model flat or tiered electricity tariff slabs, compare utility invoices, and track cost overruns." },
              { icon: FileBarChart2, title: "PDF, CSV & Excel Reports", desc: "Generate and download daily, weekly, monthly, anomaly, waste, cost, and comparison reports with charts." },
              { icon: Wrench, title: "Maintenance Workflows", desc: "Convert energy anomalies directly into assigned maintenance tasks and permanent service records." },
              { icon: ShieldCheck, title: "RBAC & Audit Logging", desc: "JWT authentication across 5 distinct user roles with full login history and traceable audit trails." },
            ].map((cap) => (
              <div key={cap.title} className="rounded-2xl border border-sage-200 bg-ivory-50/70 p-6 hover:bg-white hover:shadow-elevated transition-all">
                <div className="h-11 w-11 rounded-xl bg-forest-900 text-limeaccent-400 flex items-center justify-center mb-4">
                  <cap.icon className="w-5 h-5" />
                </div>
                <h3 className="font-display font-semibold text-lg text-forest-900">{cap.title}</h3>
                <p className="mt-2 text-sm text-sage-600 leading-relaxed">{cap.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* 8. BENEFITS & OUTCOMES */}
      <section className="py-20 px-5 sm:px-8 max-w-7xl mx-auto">
        <div className="rounded-3xl bg-forest-900 text-ivory-50 p-8 sm:p-14 grid md:grid-cols-3 gap-8 text-center">
          {[
            { icon: Zap, title: "Faster Waste Discovery", desc: "Spot overnight, weekend, and equipment anomalies in minutes instead of waiting for monthly invoices." },
            { icon: BarChart3, title: "Measurable Accountability", desc: "Track implemented recommendations, maintenance completions, and target adherence from one command center." },
            { icon: ShieldCheck, title: "Private & Self-Hosted", desc: "Zero vendor lock-in or paid external APIs. Your consumption datasets stay entirely inside your infrastructure." },
          ].map((b) => (
            <div key={b.title} className="flex flex-col items-center">
              <div className="h-12 w-12 rounded-2xl bg-limeaccent-400 text-forest-950 flex items-center justify-center mb-4">
                <b.icon className="w-6 h-6" />
              </div>
              <h3 className="font-display font-bold text-xl">{b.title}</h3>
              <p className="mt-2 text-sm text-sage-200 max-w-xs">{b.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* 9. FAQ */}
      <section id="faq" className="py-20 px-5 sm:px-8 max-w-4xl mx-auto">
        <h2 className="font-display text-3xl sm:text-4xl font-bold text-forest-900 text-center mb-10">
          Frequently Asked Questions
        </h2>
        <div className="space-y-3">
          {FAQS.map((item, idx) => (
            <div key={item.q} className="rounded-2xl bg-white border border-sage-200 overflow-hidden shadow-soft">
              <button
                onClick={() => setOpenFaq(openFaq === idx ? null : idx)}
                className="w-full flex items-center justify-between gap-4 px-6 py-4 text-left font-semibold text-forest-900"
              >
                <span>{item.q}</span>
                <ChevronDown className={`w-5 h-5 shrink-0 text-sage-500 transition-transform ${openFaq === idx ? "rotate-180" : ""}`} />
              </button>
              <AnimatePresence>
                {openFaq === idx && (
                  <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: "auto", opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    className="overflow-hidden"
                  >
                    <p className="px-6 pb-5 text-sm text-sage-600 leading-relaxed">{item.a}</p>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          ))}
        </div>
      </section>

      {/* 10. CTA & FOOTER */}
      <footer className="bg-forest-950 text-ivory-50 pt-16 pb-10 px-5 sm:px-8">
        <div className="max-w-7xl mx-auto">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 pb-12 border-b border-ivory-50/10">
            <div>
              <h3 className="font-display text-2xl sm:text-3xl font-bold">Ready to make every watt count?</h3>
              <p className="mt-2 text-sm text-sage-300">Explore the live WattWise platform with role-based dashboards and real ML pipelines.</p>
            </div>
            <div className="flex gap-3">
              <Link to="/login" className="rounded-xl bg-limeaccent-400 px-6 py-3 text-sm font-semibold text-forest-950 hover:bg-limeaccent-300 transition">
                Launch Dashboard
              </Link>
              <Link to="/register" className="rounded-xl border border-ivory-50/25 px-6 py-3 text-sm font-medium text-ivory-50 hover:bg-ivory-50/10 transition">
                Create Account
              </Link>
            </div>
          </div>
          <div className="pt-8 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-sage-400">
            <Logo dark />
            <p>© {new Date().getFullYear()} WattWise — Smart Energy Waste Detection & Intelligence System. Demo datasets are clearly labeled synthetic.</p>
          </div>
        </div>
      </footer>
    </div>
  );
};
