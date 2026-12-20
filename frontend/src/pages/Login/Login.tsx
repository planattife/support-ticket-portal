import { useNavigate } from 'react-router-dom'
import FormInput from '../../components/FormInput/FormInput'
import SubmitButton from '../../components/SubmitButton/SubmitButton'
import './Login.css'

const Login = () => {
  const navigate = useNavigate()

  return (
    <main className="login-page">
      <form
        className="login-form"
        onSubmit={(event) => {
          event.preventDefault()
          navigate('/preview')
        }}
      >
        <h1>Login</h1>
        <FormInput label="Username" name="username" type="text" autoComplete="username" />
        <FormInput label="Password" name="password" type="password" autoComplete="current-password" />
        <SubmitButton label="Login" />
      </form>
    </main>
  )
}

export default Login
