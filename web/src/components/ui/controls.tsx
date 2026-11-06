import type { ButtonHTMLAttributes, InputHTMLAttributes, ReactNode, SelectHTMLAttributes } from 'react'

type Variant = 'primary' | 'secondary' | 'danger'
const VARIANT_CLASS: Record<Variant, string> = { primary: '', secondary: 'btn-secondary', danger: 'btn-danger' }

export function Button({ variant = 'primary', block, className = '', ...rest }: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: Variant; block?: boolean }) {
  return <button className={`btn ${VARIANT_CLASS[variant]} ${block ? 'btn-block' : ''} ${className}`} {...rest} />
}

export const Input = ({ className = '', ...rest }: InputHTMLAttributes<HTMLInputElement>) => <input className={`input ${className}`} {...rest} />

export const Select = ({ className = '', ...rest }: SelectHTMLAttributes<HTMLSelectElement>) => <select className={`input ${className}`} {...rest} />

export const Field = ({ label, children }: { label: string; children: ReactNode }) => (
  <label className="field">
    {label}
    {children}
  </label>
)

export const Check = ({ label, ...rest }: InputHTMLAttributes<HTMLInputElement> & { label: string }) => (
  <label className="check"><input type="checkbox" {...rest} />{label}</label>
)

export const ErrorText = ({ error }: { error: string }) => (error ? <p className="error-text" role="alert">{error}</p> : null)
