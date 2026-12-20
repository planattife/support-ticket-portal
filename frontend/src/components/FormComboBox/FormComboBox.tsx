import { useRef, useState } from 'react'
import '../FormInput/FormInput.css'
import './FormComboBox.css'

type ComboOption = {
  value: string
  label: string
}

type FormComboBoxProps = {
  label: string
  name: string
  options: ComboOption[]
  placeholder?: string
  defaultValue?: string
  value?: string
  disabled?: boolean
  onChange?: (value: string) => void
}

const FormComboBox = ({
  label,
  name,
  options,
  placeholder = 'Select an option',
  defaultValue = '',
  value,
  disabled = false,
  onChange,
}: FormComboBoxProps) => {
  const [localValue, setLocalValue] = useState(defaultValue)
  const details = useRef<HTMLDetailsElement>(null)
  const selected = options.find((option) => option.value === (value ?? localValue))

  const selectOption = (optionValue: string) => {
    if (value === undefined) setLocalValue(optionValue)
    if (details.current) {
      details.current.open = false
    }
    onChange?.(optionValue)
  }

  const trigger = (
    <>
      <span className={selected ? undefined : 'combo-placeholder'}>
        {selected?.label ?? placeholder}
      </span>
      <span className="combo-arrow" aria-hidden="true" />
    </>
  )

  return (
    <div className="field">
      <span className="field-label">{label}</span>
      <input type="hidden" name={name} value={selected?.value ?? ''} disabled={disabled} />
      {disabled ? (
        <button type="button" className="field-input combo-trigger" aria-label={label} disabled>
          {trigger}
        </button>
      ) : (
        <details ref={details} className="combo">
          <summary className="field-input combo-trigger" aria-label={label + ': ' + (selected?.label ?? placeholder)}>
            {trigger}
          </summary>
          <div className="combo-options">
            {options.map((option) => (
              <button
                key={option.value}
                type="button"
                className="combo-option"
                onClick={() => selectOption(option.value)}
              >
                {option.label}
              </button>
            ))}
          </div>
        </details>
      )}
    </div>
  )
}

export default FormComboBox
