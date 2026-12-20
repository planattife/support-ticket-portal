import type { ComponentPropsWithoutRef } from 'react'
import '../FormInput/FormInput.css'
import './FormLargeText.css'

type FormLargeTextProps = Omit<ComponentPropsWithoutRef<'textarea'>, 'id'> & {
  label: string
}

const FormLargeText = ({ label, className, ...props }: FormLargeTextProps) => {
  return (
    <label className="field">
      <span className="field-label">{label}</span>
      <textarea
        {...props}
        className={className ? 'field-input large-text ' + className : 'field-input large-text'}
      />
    </label>
  )
}

export default FormLargeText
