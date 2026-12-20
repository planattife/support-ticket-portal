import { useState, type FormEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import FormInput from '../../components/FormInput/FormInput'
import SubmitButton from '../../components/SubmitButton/SubmitButton'
import { getApiStatus } from '../../services/api'
import { login } from '../../services/auth'
import './Login.css'

const Login = () => {
  const navigate = useNavigate()
  const [pending, setPending] = useState(false)
  const [error, setError] = useState('')

  const submitLogin = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (pending) return

    const data = new FormData(event.currentTarget)
    setPending(true)
    setError('')
    try {
      await login(String(data.get('username') ?? '').trim(), String(data.get('password') ?? ''))
      navigate('/', { replace: true })
    } catch (error) {
      setError(getApiStatus(error) === 401 ? 'Incorrect username or password.' : 'Unable to log in.')
    } finally {
      setPending(false)
    }
  }

  return (
    <main className="login-page">
      <form className="login-form" onSubmit={submitLogin}>
        <h1>Login</h1>
        <FormInput label="Username" name="username" type="text" autoComplete="username" required />
        <FormInput label="Password" name="password" type="password" autoComplete="current-password" required />
        {error && <div role="alert">{error}</div>}
        <SubmitButton label={pending ? 'Logging in…' : 'Login'} disabled={pending} />
      </form>
    </main>
  )
}

export default Login
