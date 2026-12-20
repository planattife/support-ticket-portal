import { useEffect, useRef, type ReactNode } from 'react'
import { IoClose } from 'react-icons/io5'
import './Modal.css'

export type ModalDialogProps = {
  title: string
  open: boolean
  onClose: () => void
  children?: ReactNode
}

const ModalDialog = ({ title, open, onClose, children }: ModalDialogProps) => {
  const dialog = useRef<HTMLDialogElement>(null)

  useEffect(() => {
    const element = dialog.current
    if (!element) return

    if (open && !element.open) {
      element.showModal()
    } else if (!open && element.open) {
      element.close()
    }
  }, [open])

  return (
    <dialog
      ref={dialog}
      className="modal"
      aria-label={title}
      onClick={(event) => {
        if (event.target === event.currentTarget) onClose()
      }}
      onCancel={(event) => {
        event.preventDefault()
        onClose()
      }}
    >
      <div className="modal-panel">
        <div className="modal-header">
          <div className="modal-title">{title}</div>
          <button type="button" className="modal-close" aria-label="Close modal" onClick={onClose}>
            <IoClose size={20} aria-hidden="true" />
          </button>
        </div>
        {children}
      </div>
    </dialog>
  )
}

export default ModalDialog
