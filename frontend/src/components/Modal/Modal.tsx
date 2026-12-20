import SubmitButton from '../SubmitButton/SubmitButton'
import ModalDialog, { type ModalDialogProps } from './ModalDialog'

type ModalProps = ModalDialogProps & {
  onSubmit?: (data: FormData) => void
  submitLabel?: string
  submitting?: boolean
}

const Modal = ({
  title,
  open,
  onClose,
  onSubmit,
  submitLabel = 'Submit',
  submitting = false,
  children,
}: ModalProps) => (
  <ModalDialog title={title} open={open} onClose={onClose}>
    <form
      onSubmit={(event) => {
        event.preventDefault()
        if (!submitting) onSubmit?.(new FormData(event.currentTarget))
      }}
    >
      <div className="modal-body">{children}</div>
      <div className="modal-footer">
        <SubmitButton label={submitLabel} size="small" disabled={submitting} />
      </div>
    </form>
  </ModalDialog>
)

export default Modal
