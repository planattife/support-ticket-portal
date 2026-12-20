import ModalDialog, { type ModalDialogProps } from '../Modal/ModalDialog'

const ReadModal = ({ children, ...props }: ModalDialogProps) => (
  <ModalDialog {...props}>
    <div className="modal-body">{children}</div>
  </ModalDialog>
)

export default ReadModal
