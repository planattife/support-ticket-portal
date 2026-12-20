import type { ComponentPropsWithoutRef } from 'react'
import './SubmitButton.css'

type SubmitButtonProps = Omit<ComponentPropsWithoutRef<'button'>, 'children'> & {
  label: string
  size?: 'default' | 'small'
}

const SubmitButton = ({ label, size = 'default', type = 'submit', className, ...props }: SubmitButtonProps) => {
  const buttonClass = size === 'small' ? 'submit-button submit-small' : 'submit-button'

  return (
    <button
      {...props}
      type={type}
      className={className ? buttonClass + ' ' + className : buttonClass}
    >
      {label}
    </button>
  )
}

export default SubmitButton
