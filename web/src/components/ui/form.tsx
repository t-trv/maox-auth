import type { ComponentProps, ReactNode } from 'react'

export const Input = ({ className = '', ...rest }: ComponentProps<'input'>) => <input className={`input ${className}`} {...rest} />

export const Select = ({ className = '', ...rest }: ComponentProps<'select'>) => <select className={`input ${className}`} {...rest} />

export const Field = ({ label, children }: { label: string; children: ReactNode }) => (
  <label className="field">
    {label}
    {children}
  </label>
)

export const Check = ({ label, ...rest }: ComponentProps<'input'> & { label: string }) => (
  <label className="check"><input type="checkbox" {...rest} />{label}</label>
)

/** Công tắc bật/tắt; `aria-label` bắt buộc khi không bọc trong nhãn có chữ. */
export const Switch = (props: Omit<ComponentProps<'input'>, 'type'>) => (
  <span className="switch"><input type="checkbox" role="switch" {...props} /><span /></span>
)

export const ErrorText = ({ error }: { error: string }) => (error ? <p className="error-text" role="alert">{error}</p> : null)
