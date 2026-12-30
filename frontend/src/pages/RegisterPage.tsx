import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useAuth } from "@/hooks/useAuth";
import { useToast } from "@/hooks/useToast";
import { extractApiError } from "@/services/api";
import { Button, Card, Input, Logo, Select } from "@/components/ui";

const schema = z
  .object({
    first_name: z.string().min(1, "First name is required"),
    last_name: z.string().min(1, "Last name is required"),
    email: z.string().email("Enter a valid email"),
    organization_name: z.string().optional(),
    role: z.enum(["org_admin", "facility_manager", "energy_analyst", "building_operator"]),
    password: z.string().min(8, "Password must be at least 8 characters"),
    password_confirm: z.string().min(8, "Confirm your password"),
  })
  .refine((d) => d.password === d.password_confirm, {
    message: "Passwords do not match",
    path: ["password_confirm"],
  });

type FormValues = z.infer<typeof schema>;

export const RegisterPage: React.FC = () => {
  const { register: registerUser } = useAuth();
  const navigate = useNavigate();
  const toast = useToast();
  const [submitting, setSubmitting] = useState(false);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { role: "energy_analyst" },
  });

  const onSubmit = async (values: FormValues) => {
    setSubmitting(true);
    try {
      await registerUser(values as Record<string, string>);
      toast.push("Account created! Welcome to WattWise.", "success");
      navigate("/dashboard");
    } catch (err) {
      toast.push(extractApiError(err, "Registration failed."), "error");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-ivory-100 p-6">
      <Card className="w-full max-w-lg p-7 sm:p-9">
        <Link to="/" className="inline-block mb-6"><Logo /></Link>
        <h1 className="font-display text-2xl font-bold text-forest-900">Create your WattWise account</h1>
        <p className="mt-1 text-sm text-sage-600">Set up access to monitor buildings, detect waste, and forecast energy.</p>

        <form onSubmit={handleSubmit(onSubmit)} className="mt-6 space-y-4">
          <div className="grid sm:grid-cols-2 gap-4">
            <Input label="First name" {...register("first_name")} error={errors.first_name?.message} />
            <Input label="Last name" {...register("last_name")} error={errors.last_name?.message} />
          </div>
          <Input label="Work email" type="email" {...register("email")} error={errors.email?.message} />
          <div className="grid sm:grid-cols-2 gap-4">
            <Input label="Organization name (optional)" placeholder="GreenTech Estates" {...register("organization_name")} />
            <Select label="Role" {...register("role")}>
              <option value="energy_analyst">Energy Analyst</option>
              <option value="facility_manager">Facility Manager</option>
              <option value="org_admin">Organization Administrator</option>
              <option value="building_operator">Building Operator</option>
            </Select>
          </div>
          <div className="grid sm:grid-cols-2 gap-4">
            <Input label="Password" type="password" {...register("password")} error={errors.password?.message} />
            <Input label="Confirm password" type="password" {...register("password_confirm")} error={errors.password_confirm?.message} />
          </div>
          <Button type="submit" variant="lime" size="lg" className="w-full" disabled={submitting}>
            {submitting ? "Creating account..." : "Create Account"}
          </Button>
        </form>
        <p className="mt-5 text-center text-xs text-sage-600">
          Already have an account?{" "}
          <Link to="/login" className="font-semibold text-forest-900 hover:underline">Sign in</Link>
        </p>
      </Card>
    </div>
  );
};
