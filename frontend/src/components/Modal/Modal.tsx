import { useEffect, useRef, type ReactNode } from 'react'
import { IoClose } from 'react-icons/io5'
import SubmitButton from '../SubmitButton/SubmitButton'
import './Modal.css'

type ModalProps = {
  title: string
  open: boolean
  onClose: () => void
  onSubmit?: () => void
  submitLabel?: string
  children?: ReactNode
}

const Modal = ({
  title,
  open,
  onClose,
  onSubmit,
  submitLabel = 'Submit',
  children,
}: ModalProps) => {
  const dialog = useRef<HTMLDialogElement>(null)

  useEffect(() => {
    if (open && !dialog.current?.open) {
      dialog.current?.showModal()
    } else if (!open && dialog.current?.open) {
      dialog.current.close()
    }
  }, [open])

  return (
    <dialog
      ref={dialog}
      className="modal"
      aria-label={title}
      onClick={(event) => {
        if (event.target === event.currentTarget) {
          onClose()
        }
      }}
      onCancel={(event) => {
        event.preventDefault()
        onClose()
      }}
    >
      <form
        className="modal-panel"
        onSubmit={(event) => {
          event.preventDefault()
          onSubmit?.()
        }}
      >
        <div className="modal-header">
          <div className="modal-title">{title}</div>
          <button type="button" className="modal-close" aria-label="Close modal" onClick={onClose}>
            <IoClose size={20} aria-hidden="true" />
          </button>
        </div>
        <div className="modal-body">{children}</div>
        <div className="modal-footer">
          <SubmitButton label={submitLabel} size="small" />
        </div>
      </form>
    </dialog>
  )
}

export default Modal
