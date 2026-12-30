import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api, extractApiError } from "@/services/api";
import { useToast } from "@/hooks/useToast";
import { Button, Card, Input, Logo } from "@/components/ui";

export const ForgotPasswordPage: React.FC = () => {
  const toast = useToast();
  const navigate = useNavigate();
  const [step, setStep] = useState<"request" | "confirm">("request");
  const [email, setEmail] = useState("");
  const [token, setToken] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [loading, setLoading] = useState(false);

  const requestReset = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const { data } = await api.post("/auth/password-reset/", { email });
      toast.push(data.detail, "success");
      if (data.dev_reset_token) {
        setToken(data.dev_reset_token);
      }
      setStep("confirm");
    } catch (err) {
      toast.push(extractApiError(err), "error");
    } finally {
      setLoading(false);
    }
  };

  const confirmReset = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const { data } = await api.post("/auth/password-reset/confirm/", { token, new_password: newPassword });
      toast.push(data.detail, "success");
      navigate("/login");
    } catch (err) {
      toast.push(extractApiError(err), "error");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-ivory-100 p-6">
      <Card className="w-full max-w-md p-7">
        <Link to="/" className="inline-block mb-6"><Logo /></Link>
        <h1 className="font-display text-2xl font-bold text-forest-900">
          {step === "request" ? "Reset your password" : "Set a new password"}
        </h1>
        <p className="mt-1 text-sm text-sage-600">
          {step === "request"
            ? "Generate a secure local reset token for your account."
            : "Paste your reset token and choose a new password (min 8 chars)."}
        </p>

        {step === "request" ? (
          <form onSubmit={requestReset} className="mt-6 space-y-4">
            <Input label="Account email" type="email" required value={email} onChange={(e) => setEmail(e.target.value)} />
            <Button type="submit" variant="primary" className="w-full" disabled={loading}>
              {loading ? "Generating token..." : "Request Reset Token"}
            </Button>
          </form>
        ) : (
          <form onSubmit={confirmReset} className="mt-6 space-y-4">
            <Input label="Reset token" required value={token} onChange={(e) => setToken(e.target.value)} />
            <Input label="New password" type="password" required minLength={8} value={newPassword} onChange={(e) => setNewPassword(e.target.value)} />
            <Button type="submit" variant="lime" className="w-full" disabled={loading}>
              {loading ? "Updating..." : "Reset Password"}
            </Button>
          </form>
        )}

        <p className="mt-5 text-center text-xs text-sage-600">
          <Link to="/login" className="font-semibold text-forest-900 hover:underline">Back to sign in</Link>
        </p>
      </Card>
    </div>
  );
};
