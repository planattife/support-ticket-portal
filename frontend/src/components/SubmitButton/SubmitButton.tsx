import type { ComponentPropsWithoutRef } from 'react'
import './SubmitButton.css'

type SubmitButtonProps = Omit<ComponentPropsWithoutRef<'button'>, 'children' | 'type'> & {
  label: string
}

const SubmitButton = ({ label, className, ...props }: SubmitButtonProps) => {
  return (
    <button
      {...props}
      type="submit"
      className={className ? 'submit-button ' + className : 'submit-button'}
    >
      {label}
    </button>
  )
}

export default SubmitButton
