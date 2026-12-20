import type { ComponentPropsWithoutRef } from 'react'
import './SubmitButton.css'

type SubmitButtonProps = Omit<ComponentPropsWithoutRef<'button'>, 'children' | 'type'> & {
  label: string
  size?: 'default' | 'small'
}

const SubmitButton = ({ label, size = 'default', className, ...props }: SubmitButtonProps) => {
  const buttonClass = size === 'small' ? 'submit-button submit-small' : 'submit-button'

  return (
    <button
      {...props}
      type="submit"
      className={className ? buttonClass + ' ' + className : buttonClass}
    >
      {label}
    </button>
  )
}

export default SubmitButton
