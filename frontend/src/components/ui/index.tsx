'use client';

import { forwardRef, type ReactNode, type ButtonHTMLAttributes, type InputHTMLAttributes, useState, useEffect } from 'react';
import { X, Check, AlertCircle, Info } from 'lucide-react';
import { cn, getInitials } from '@/lib/utils';

/* ─── Button ─────────────────────────────────── */
interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'ghost' | 'danger';
  size?: 'sm' | 'md' | 'lg';
  loading?: boolean;
  icon?: ReactNode;
}

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ variant = 'primary', size = 'md', loading, icon, children, className, disabled, ...props }, ref) => {
    const variants = {
      primary: 'btn-primary',
      secondary: 'btn-secondary',
      ghost: 'btn-ghost',
      danger: 'inline-flex items-center justify-center rounded-[10px] text-white font-medium bg-danger hover:bg-red-600 transition-all',
    };
    const sizes = {
      sm: 'px-3 py-1.5 text-xs',
      md: 'px-5 py-2.5 text-sm',
      lg: 'px-7 py-3 text-base',
    };
    return (
      <button
        ref={ref}
        className={cn(variants[variant], sizes[size], loading && 'opacity-70 cursor-wait', className)}
        disabled={disabled || loading}
        {...props}
      >
        {loading ? (
          <svg className="animate-spin w-4 h-4 mr-2" viewBox="0 0 24 24">
            <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="3" fill="none" strokeDasharray="60 100" />
          </svg>
        ) : icon ? (
          <span className="mr-2">{icon}</span>
        ) : null}
        {children}
      </button>
    );
  }
);
Button.displayName = 'Button';


/* ─── Input ──────────────────────────────────── */
interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  hint?: string;
}

export const Input = forwardRef<HTMLInputElement, InputProps>(
  ({ label, error, hint, className, ...props }, ref) => (
    <div className="space-y-1.5">
      {label && <label className="block text-sm font-medium text-[var(--text-secondary)]">{label}</label>}
      <input ref={ref} className={cn('input-field', error && 'border-danger focus:border-danger focus:ring-danger/20', className)} {...props} />
      {error && <p className="text-xs text-danger">{error}</p>}
      {hint && !error && <p className="text-xs text-[var(--text-lighter)]">{hint}</p>}
    </div>
  )
);
Input.displayName = 'Input';


/* ─── TextArea ───────────────────────────────── */
interface TextAreaProps extends React.TextareaHTMLAttributes<HTMLTextAreaElement> {
  label?: string;
  error?: string;
  charCount?: boolean;
}

export const TextArea = forwardRef<HTMLTextAreaElement, TextAreaProps>(
  ({ label, error, charCount, maxLength, className, value, ...props }, ref) => (
    <div className="space-y-1.5">
      {label && (
        <div className="flex justify-between">
          <label className="text-sm font-medium text-[var(--text-secondary)]">{label}</label>
          {charCount && maxLength && (
            <span className="text-xs text-[var(--text-lighter)]">{String(value || '').length}/{maxLength}</span>
          )}
        </div>
      )}
      <textarea
        ref={ref}
        maxLength={maxLength}
        value={value}
        className={cn('input-field resize-none', error && 'border-danger', className)}
        {...props}
      />
      {error && <p className="text-xs text-danger">{error}</p>}
    </div>
  )
);
TextArea.displayName = 'TextArea';


/* ─── Avatar ─────────────────────────────────── */
interface AvatarProps {
  src?: string | null;
  name: string;
  size?: 'xs' | 'sm' | 'md' | 'lg' | 'xl';
  className?: string;
}

export function Avatar({ src, name, size = 'md', className }: AvatarProps) {
  const sizes = { xs: 'w-6 h-6 text-2xs', sm: 'w-8 h-8 text-xs', md: 'w-10 h-10 text-sm', lg: 'w-14 h-14 text-lg', xl: 'w-20 h-20 text-xl' };
  return src ? (
    <img src={src} alt={name} className={cn(sizes[size], 'rounded-full object-cover', className)} />
  ) : (
    <div className={cn(sizes[size], 'rounded-full bg-pravya-gradient flex items-center justify-center text-white font-semibold', className)}>
      {getInitials(name)}
    </div>
  );
}


/* ─── Modal ──────────────────────────────────── */
interface ModalProps {
  open: boolean;
  onClose: () => void;
  title?: string;
  children: ReactNode;
  size?: 'sm' | 'md' | 'lg';
}

export function Modal({ open, onClose, title, children, size = 'md' }: ModalProps) {
  useEffect(() => {
    if (open) document.body.style.overflow = 'hidden';
    return () => { document.body.style.overflow = ''; };
  }, [open]);

  if (!open) return null;

  const sizes = { sm: 'max-w-sm', md: 'max-w-lg', lg: 'max-w-2xl' };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      <div className="absolute inset-0 bg-black/50 backdrop-blur-sm" onClick={onClose} />
      <div className={cn('relative bg-[var(--surface)] rounded-xl shadow-xl w-full animate-scale-in', sizes[size])}>
        {title && (
          <div className="flex items-center justify-between px-6 py-4 border-b border-[var(--border-light)]">
            <h3 className="text-lg font-semibold text-[var(--text)]">{title}</h3>
            <button onClick={onClose} className="p-1 rounded-lg hover:bg-[var(--surface-hover)]">
              <X className="w-5 h-5 text-[var(--text-lighter)]" />
            </button>
          </div>
        )}
        <div className="px-6 py-4">{children}</div>
      </div>
    </div>
  );
}


/* ─── Toast ──────────────────────────────────── */
type ToastType = 'success' | 'error' | 'info' | 'warning';

interface ToastData {
  id: string;
  type: ToastType;
  message: string;
}

let toastListeners: ((toasts: ToastData[]) => void)[] = [];
let toasts: ToastData[] = [];

export function showToast(type: ToastType, message: string) {
  const id = Math.random().toString(36).slice(2);
  toasts = [...toasts, { id, type, message }];
  toastListeners.forEach(l => l(toasts));
  setTimeout(() => {
    toasts = toasts.filter(t => t.id !== id);
    toastListeners.forEach(l => l(toasts));
  }, 4000);
}

export function ToastContainer() {
  const [items, setItems] = useState<ToastData[]>([]);

  useEffect(() => {
    toastListeners.push(setItems);
    return () => { toastListeners = toastListeners.filter(l => l !== setItems); };
  }, []);

  const icons = { success: Check, error: AlertCircle, info: Info, warning: AlertCircle };
  const colors = {
    success: 'bg-success-light border-success text-success',
    error: 'bg-danger-light border-danger text-danger',
    info: 'bg-info-light border-info text-info',
    warning: 'bg-warning-light border-warning text-warning',
  };

  return (
    <div className="fixed bottom-4 right-4 z-[100] space-y-2">
      {items.map(toast => {
        const Icon = icons[toast.type];
        return (
          <div key={toast.id} className={cn('flex items-center gap-3 px-4 py-3 rounded-lg border shadow-lg animate-slide-up', colors[toast.type])}>
            <Icon className="w-5 h-5 flex-shrink-0" />
            <p className="text-sm font-medium">{toast.message}</p>
          </div>
        );
      })}
    </div>
  );
}


/* ─── Toggle ─────────────────────────────────── */
interface ToggleProps {
  checked: boolean;
  onChange: (checked: boolean) => void;
  label?: string;
  description?: string;
}

export function Toggle({ checked, onChange, label, description }: ToggleProps) {
  return (
    <div className="flex items-center justify-between">
      <div>
        {label && <p className="text-sm font-medium text-[var(--text)]">{label}</p>}
        {description && <p className="text-xs text-[var(--text-lighter)] mt-0.5">{description}</p>}
      </div>
      <button
        role="switch"
        aria-checked={checked}
        onClick={() => onChange(!checked)}
        className={cn('toggle-switch', checked ? 'bg-pravya-primary' : 'bg-[var(--border)]')}
      >
        <span className={cn(
          'inline-block w-5 h-5 bg-white rounded-full shadow-sm transition-transform duration-200',
          checked ? 'translate-x-[22px]' : 'translate-x-[2px]',
          'mt-[3px]',
        )} />
      </button>
    </div>
  );
}


/* ─── Select ─────────────────────────────────── */
interface SelectProps extends React.SelectHTMLAttributes<HTMLSelectElement> {
  label?: string;
  error?: string;
  options: { value: string; label: string }[];
}

export const Select = forwardRef<HTMLSelectElement, SelectProps>(
  ({ label, error, options, className, ...props }, ref) => (
    <div className="space-y-1.5">
      {label && <label className="block text-sm font-medium text-[var(--text-secondary)]">{label}</label>}
      <select ref={ref} className={cn('input-field', error && 'border-danger', className)} {...props}>
        <option value="">Select...</option>
        {options.map(o => <option key={o.value} value={o.value}>{o.label}</option>)}
      </select>
      {error && <p className="text-xs text-danger">{error}</p>}
    </div>
  )
);
Select.displayName = 'Select';


/* ─── Empty State ────────────────────────────── */
export function EmptyState({ icon, title, description, action }: {
  icon?: ReactNode;
  title: string;
  description?: string;
  action?: ReactNode;
}) {
  return (
    <div className="flex flex-col items-center justify-center py-12 text-center">
      {icon && <div className="mb-4 text-[var(--text-lighter)]">{icon}</div>}
      <h3 className="text-lg font-semibold text-[var(--text)]">{title}</h3>
      {description && <p className="text-sm text-[var(--text-light)] mt-1 max-w-sm">{description}</p>}
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}
