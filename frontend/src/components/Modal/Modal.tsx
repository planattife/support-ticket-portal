import SubmitButton from '../SubmitButton/SubmitButton'
import ModalDialog, { type ModalDialogProps } from './ModalDialog'

type ModalProps = ModalDialogProps & {
  onSubmit?: () => void
  submitLabel?: string
}

const Modal = ({
  title,
  open,
  onClose,
  onSubmit,
  submitLabel = 'Submit',
  children,
}: ModalProps) => (
  <ModalDialog title={title} open={open} onClose={onClose}>
    <form
      onSubmit={(event) => {
        event.preventDefault()
        onSubmit?.()
      }}
    >
      <div className="modal-body">{children}</div>
      <div className="modal-footer">
        <SubmitButton label={submitLabel} size="small" />
      </div>
    </form>
  </ModalDialog>
)

export default Modal
