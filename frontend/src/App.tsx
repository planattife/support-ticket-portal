import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import ChangeLogTable from './components/ChangeLogTable/ChangeLogTable'
import FormComboBox from './components/FormComboBox/FormComboBox'
import FormInput from './components/FormInput/FormInput'
import FormLargeText from './components/FormLargeText/FormLargeText'
import KanbanBoard from './components/KanbanBoard/KanbanBoard'
import KanbanCard from './components/KanbanCard/KanbanCard'
import KanbanLane from './components/KanbanLane/KanbanLane'
import Modal from './components/Modal/Modal'
import SubmitButton from './components/SubmitButton/SubmitButton'
import TopBar from './components/TopBar/TopBar'
import { boardLanes } from './data/sampleTickets'
import './App.css'

const App = () => {
  const navigate = useNavigate()
  const [modalOpen, setModalOpen] = useState(false)
  const closeModal = () => setModalOpen(false)

  return (
    <main className="preview">
      <TopBar
        title="Support Tickets Portal"
        userName="demo_employee"
        role="Employee"
        onLogout={() => navigate('/login')}
      />
      <form className="preview-form" onSubmit={(event) => event.preventDefault()}>
        <h1>Form Components</h1>
        <FormInput
          label="Test"
          name="test"
          type="text"
          placeholder="Type your text"
        />
        <FormLargeText
          label="Large Text"
          name="large-text"
          placeholder="Type your large text"
        />
        <FormComboBox
          label="Select your option"
          name="options"
          options={[
            { value: '1', label: 'Option 1' },
            { value: '2', label: 'Option 2' },
            { value: '3', label: 'Option 3' },
          ]}
        />
        <SubmitButton label="Submit" />
      </form>
      <div className="kanban-preview">
        <h1>Kanban</h1>
        <div className="kanban-examples">
          <KanbanLane name="New" />
          <KanbanCard
            priority="Urgent"
            title="Cannot connect to the VPN"
            category="IT"
            date="2026-12-20T13:30:00Z"
          />
        </div>
      </div>
      <KanbanBoard lanes={boardLanes} className="kanban-board" aria-label="Kanban board preview" tabIndex={0} />
      <button
        type="button"
        className="open-modal"
        aria-haspopup="dialog"
        onClick={() => setModalOpen(true)}
      >
        Open modal
      </button>
      <Modal title="Example form" open={modalOpen} onClose={closeModal} onSubmit={closeModal}>
        <div className="modal-preview-fields">
          <FormInput label="Title" name="title" placeholder="Enter a ticket title" />
          <FormLargeText label="Description" name="description" placeholder="Describe the issue" />
          <ChangeLogTable
            entries={[
              { id: 1, status: 'Open', modifiedAt: '2026-12-19T14:30:00Z' },
              { id: 2, status: 'In Progress', modifiedAt: '2026-12-20T12:15:00Z' },
            ]}
          />
        </div>
      </Modal>
    </main>
  )
}

export default App
