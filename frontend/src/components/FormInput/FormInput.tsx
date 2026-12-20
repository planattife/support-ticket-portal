import { useId, type ComponentPropsWithoutRef } from 'react'
import './FormInput.css'

type FormInputProps = ComponentPropsWithoutRef<'input'> & {
  label: string
}

const FormInput = ({ label, id, className, ...props }: FormInputProps) => {
  const generatedId = useId()
  const inputId = id ?? generatedId

  return (
    <div className="field">
      <label className="field-label" htmlFor={inputId}>{label}</label>
      <input
        {...props}
        id={inputId}
        className={className ? 'field-input ' + className : 'field-input'}
      />
    </div>
  )
}

export default FormInput
