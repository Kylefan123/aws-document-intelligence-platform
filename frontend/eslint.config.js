import js from '@eslint/js'
import tsPlugin from '@typescript-eslint/eslint-plugin'
import reactHooks from 'eslint-plugin-react-hooks'
import reactRefresh from 'eslint-plugin-react-refresh'

export default [
  { ignores: ['dist', 'node_modules'] },

  // JS recommended baseline
  js.configs.recommended,

  // TypeScript: registers plugin + applies recommended rules to *.ts / *.tsx
  ...tsPlugin.configs['flat/recommended'],

  // React hooks rules (flat config, includes plugin registration)
  reactHooks.configs['recommended-latest'],

  // React Refresh (Vite HMR guard)
  {
    files: ['**/*.{ts,tsx}'],
    plugins: { 'react-refresh': reactRefresh },
    rules: {
      'react-refresh/only-export-components': ['warn', { allowConstantExport: true }],
    },
  },
]
