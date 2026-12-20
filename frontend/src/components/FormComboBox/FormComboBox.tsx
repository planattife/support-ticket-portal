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
  onChange?: (value: string) => void
}

const FormComboBox = ({
  label,
  name,
  options,
  placeholder = 'Select an option',
  defaultValue = '',
  onChange,
}: FormComboBoxProps) => {
  const [value, setValue] = useState(defaultValue)
  const details = useRef<HTMLDetailsElement>(null)
  const selected = options.find((option) => option.value === value)

  const selectOption = (optionValue: string) => {
    setValue(optionValue)
    if (details.current) {
      details.current.open = false
    }
    onChange?.(optionValue)
  }

  return (
    <div className="field">
      <span className="field-label">{label}</span>
      <input type="hidden" name={name} value={selected?.value ?? ''} />
      <details
        ref={details}
        className="combo"
      >
        <summary
          className="field-input combo-trigger"
        >
          <span className={selected ? undefined : 'combo-placeholder'}>
            {selected?.label ?? placeholder}
          </span>
          <span className="combo-arrow" />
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
    </div>
  )
}

export default FormComboBox
