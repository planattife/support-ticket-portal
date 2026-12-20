const dateFormat = new Intl.DateTimeFormat('en-GB', {
  day: '2-digit',
  month: '2-digit',
  year: 'numeric',
})

const timeFormat = new Intl.DateTimeFormat('en-GB', {
  hour: '2-digit',
  minute: '2-digit',
  hourCycle: 'h23',
})

export const formatDateTime = (timestamp: string) => {
  // SQLite can return UTC timestamps without an offset.
  const hasOffset = /(?:Z|[+-]\d{2}:\d{2})$/i.test(timestamp)
  const date = new Date(hasOffset ? timestamp : timestamp + 'Z')
  return dateFormat.format(date) + ' ' + timeFormat.format(date)
}
