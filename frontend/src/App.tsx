import FormComboBox from './components/FormComboBox/FormComboBox'
import FormInput from './components/FormInput/FormInput'
import FormLargeText from './components/FormLargeText/FormLargeText'
import SubmitButton from './components/SubmitButton/SubmitButton'
import './App.css'

const App = () => {
  return (
    <main className="preview">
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
    </main>
  )
}

export default App
