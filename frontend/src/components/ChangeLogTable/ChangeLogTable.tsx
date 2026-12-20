import { formatDateTime } from '../../utils/formatDateTime'
import './ChangeLogTable.css'

type ChangeLogEntry = {
  id: number
  status: string
  modifiedAt: string
}

type ChangeLogTableProps = {
  entries: readonly ChangeLogEntry[]
}

const ChangeLogTable = ({ entries }: ChangeLogTableProps) => (
  <table className="change-log" aria-label="Status change log">
    <thead>
      <tr>
        <th scope="col">Status</th>
        <th scope="col">Modification Date</th>
      </tr>
    </thead>
    <tbody>
      {entries.map(({ id, status, modifiedAt }) => (
        <tr key={id}>
          <td>{status}</td>
          <td><time dateTime={modifiedAt}>{formatDateTime(modifiedAt)}</time></td>
        </tr>
      ))}
    </tbody>
  </table>
)

export default ChangeLogTable
