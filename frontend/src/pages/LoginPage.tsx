import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { ArrowRight, Shield } from "lucide-react";
import { useAuth } from "@/hooks/useAuth";
import { useToast } from "@/hooks/useToast";
import { extractApiError } from "@/services/api";
import { Button, Input, Logo } from "@/components/ui";
import heroBuilding from "@/assets/hero-building.jpg";

const schema = z.object({
  email: z.string().email("Enter a valid email address"),
  password: z.string().min(6, "Password must be at least 6 characters"),
});

type FormValues = z.infer<typeof schema>;

const DEMO_ACCOUNTS = [
  { label: "Super Admin", email: "admin@wattwise.local" },
  { label: "Org Admin", email: "orgadmin@wattwise.local" },
  { label: "Facility Mgr", email: "manager@wattwise.local" },
  { label: "Energy Analyst", email: "analyst@wattwise.local" },
  { label: "Operator", email: "operator@wattwise.local" },
];

export const LoginPage: React.FC = () => {
  const { login } = useAuth();
  const navigate = useNavigate();
  const toast = useToast();
  const [submitting, setSubmitting] = useState(false);
  const {
    register,
    handleSubmit,
    setValue,
    formState: { errors },
  } = useForm<FormValues>({ resolver: zodResolver(schema) });

  const onSubmit = async (values: FormValues) => {
    setSubmitting(true);
    try {
      await login(values.email, values.password);
      toast.push("Welcome back to WattWise.", "success");
      navigate("/dashboard");
    } catch (err) {
      toast.push(extractApiError(err, "Invalid email or password."), "error");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen grid lg:grid-cols-2 bg-ivory-100">
      <div className="hidden lg:flex relative overflow-hidden bg-forest-950 p-12 flex-col justify-between text-ivory-50">
        <img src={heroBuilding} alt="WattWise building" className="absolute inset-0 w-full h-full object-cover opacity-40" />
        <div className="absolute inset-0 bg-gradient-to-br from-forest-950/95 via-forest-900/80 to-forest-950/70" />
        <div className="relative z-10">
          <Link to="/"><Logo dark /></Link>
        </div>
        <div className="relative z-10 max-w-md">
          <h2 className="font-display text-4xl font-bold leading-tight">
            Intelligent energy. <span className="text-limeaccent-400">Lower waste.</span> Smarter buildings.
          </h2>
          <p className="mt-4 text-sm text-sage-200 leading-relaxed">
            Monitor consumption across floors, zones, and equipment, detect unusual usage with Isolation Forest, and forecast upcoming load with validated regression models.
          </p>
        </div>
        <p className="relative z-10 text-xs text-sage-300">Self-hosted · Zero paid APIs · Role-based security</p>
      </div>

      <div className="flex items-center justify-center p-6 sm:p-10">
        <div className="w-full max-w-md">
          <div className="lg:hidden mb-8">
            <Link to="/"><Logo /></Link>
          </div>
          <h1 className="font-display text-3xl font-bold text-forest-900">Sign in to WattWise</h1>
          <p className="mt-1.5 text-sm text-sage-600">Enter your workspace credentials to access energy analytics.</p>

          <form onSubmit={handleSubmit(onSubmit)} className="mt-7 space-y-4">
            <Input label="Email address" type="email" placeholder="you@company.com" {...register("email")} error={errors.email?.message} />
            <Input label="Password" type="password" placeholder="••••••••" {...register("password")} error={errors.password?.message} />
            <div className="flex items-center justify-between text-xs">
              <Link to="/forgot-password" className="text-forest-700 font-medium hover:underline">
                Forgot password?
              </Link>
              <Link to="/register" className="text-sage-600 hover:text-forest-900">
                Create account
              </Link>
            </div>
            <Button type="submit" variant="lime" size="lg" className="w-full" disabled={submitting}>
              {submitting ? "Signing in..." : <>Sign in <ArrowRight className="w-4 h-4" /></>}
            </Button>
          </form>

          <div className="mt-8 rounded-2xl border border-sage-200 bg-white p-4">
            <p className="text-xs font-semibold text-forest-900 flex items-center gap-1.5 mb-2.5">
              <Shield className="w-3.5 h-3.5 text-forest-600" /> Local Demo Accounts (password: <code className="text-[11px] bg-sage-100 px-1.5 rounded">WattWise@123</code>)
            </p>
            <div className="flex flex-wrap gap-1.5">
              {DEMO_ACCOUNTS.map((acc) => (
                <button
                  key={acc.email}
                  type="button"
                  onClick={() => {
                    setValue("email", acc.email);
                    setValue("password", "WattWise@123");
                  }}
                  className="rounded-lg border border-sage-200 bg-ivory-50 px-2.5 py-1 text-xs font-medium text-forest-900 hover:bg-limeaccent-400/25 hover:border-limeaccent-600/40 transition"
                >
                  {acc.label}
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
