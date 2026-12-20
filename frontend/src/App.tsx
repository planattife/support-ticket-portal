import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import FormComboBox from './components/FormComboBox/FormComboBox'
import FormInput from './components/FormInput/FormInput'
import FormLargeText from './components/FormLargeText/FormLargeText'
import KanbanCard from './components/KanbanCard/KanbanCard'
import KanbanLane from './components/KanbanLane/KanbanLane'
import Modal from './components/Modal/Modal'
import SubmitButton from './components/SubmitButton/SubmitButton'
import TopBar from './components/TopBar/TopBar'
import './App.css'

const boardLanes = [
  {
    name: 'Open',
    cards: [
      { priority: 'Urgent', title: 'Cannot connect to the VPN', category: 'IT', date: 'December 20' },
      { priority: 'Medium', title: 'Meeting room lights flicker', category: 'Facilities', date: 'December 20' },
    ],
  },
  {
    name: 'In Progress',
    cards: [
      { priority: 'High', title: 'Shared printer is offline', category: 'IT', date: 'December 19' },
      { priority: 'Low', title: 'Update emergency contact details', category: 'HR', date: 'December 20' },
    ],
  },
  {
    name: 'Resolved',
    cards: [
      { priority: 'Medium', title: 'Replace damaged desk chair', category: 'Facilities', date: 'December 18' },
      { priority: 'High', title: 'Restore shared folder access', category: 'IT', date: 'December 19' },
    ],
  },
  {
    name: 'Closed',
    cards: [
      { priority: 'Low', title: 'Request a copy of the holiday policy', category: 'HR', date: 'December 17' },
      { priority: 'Medium', title: 'Fix the break room door latch', category: 'Facilities', date: 'December 18' },
    ],
  },
] as const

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
        onLogout={() => navigate('/')}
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
            date="December 20"
          />
        </div>
      </div>
      <div className="kanban-board" role="region" aria-label="Kanban board preview" tabIndex={0}>
        {boardLanes.map(({ name, cards }) => (
          <KanbanLane key={name} name={name}>
            {cards.map((card) => (
              <KanbanCard key={card.title} {...card} />
            ))}
          </KanbanLane>
        ))}
      </div>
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
        </div>
      </Modal>
    </main>
  )
}

export default App
