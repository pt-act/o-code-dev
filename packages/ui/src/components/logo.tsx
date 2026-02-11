export const Mark = (props: { class?: string }) => {
  return (
    <svg
      data-component="logo-mark"
      classList={{ [props.class ?? ""]: !!props.class }}
      viewBox="0 0 32 32"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
    >
      <path
        data-slot="logo-mark-face"
        d="M16 4C9.373 4 4 9.373 4 16s5.373 12 12 12 12-5.373 12-12S22.627 4 16 4zm0 20c-4.418 0-8-3.582-8-8s3.582-8 8-8 8 3.582 8 8-3.582 8-8 8z"
        fill="var(--icon-strong-base)"
      />
      <circle data-slot="logo-mark-eye-open" cx="12" cy="14" r="2" fill="var(--icon-strong-base)" />
      <path
        data-slot="logo-mark-wink"
        d="M18 14c0 0 1.5-1.5 3 0"
        stroke="var(--icon-strong-base)"
        stroke-width="2"
        stroke-linecap="round"
      />
      <path
        data-slot="logo-mark-smile"
        d="M11 19c1.5 2 3.5 2.5 5 2.5s3.5-.5 5-2.5"
        stroke="var(--icon-strong-base)"
        stroke-width="2"
        stroke-linecap="round"
      />
      <path
        data-slot="logo-mark-bracket-left"
        d="M2 10L0 16l2 6"
        stroke="var(--icon-weak-base)"
        stroke-width="2"
        stroke-linecap="round"
        stroke-linejoin="round"
      />
      <path
        data-slot="logo-mark-bracket-right"
        d="M30 10l2 6-2 6"
        stroke="var(--icon-weak-base)"
        stroke-width="2"
        stroke-linecap="round"
        stroke-linejoin="round"
      />
    </svg>
  )
}

export const Logo = (props: { class?: string }) => {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 180 40"
      fill="none"
      classList={{ [props.class ?? ""]: !!props.class }}
    >
      <g>
        <path
          data-slot="logo-wordmark-o-ring"
          d="M20 4C10.611 4 3 11.611 3 21s7.611 17 17 17 17-7.611 17-17S29.389 4 20 4zm0 28c-6.075 0-11-4.925-11-11S13.925 10 20 10s11 4.925 11 11-4.925 11-11 11z"
          fill="var(--icon-base)"
        />
        <circle data-slot="logo-wordmark-eye" cx="15" cy="18" r="2.5" fill="var(--icon-base)" />
        <path
          data-slot="logo-wordmark-wink"
          d="M23 18c0 0 2-2 4 0"
          stroke="var(--icon-base)"
          stroke-width="2.5"
          stroke-linecap="round"
        />
        <path
          data-slot="logo-wordmark-smile"
          d="M13 25c2 2.5 4.5 3 7 3s5-.5 7-3"
          stroke="var(--icon-base)"
          stroke-width="2.5"
          stroke-linecap="round"
        />
        <path
          data-slot="logo-wordmark-hyphen"
          d="M44 21h8"
          stroke="var(--icon-base)"
          stroke-width="4"
          stroke-linecap="round"
        />
        <path
          data-slot="logo-wordmark-c"
          d="M76 11c-7.18 0-13 5.82-13 13s5.82 13 13 13c4.97 0 9.3-2.79 11.5-6.88"
          stroke="var(--icon-strong-base)"
          stroke-width="5"
          stroke-linecap="round"
        />
        <path
          data-slot="logo-wordmark-o2-ring"
          d="M108 11c-7.18 0-13 5.82-13 13s5.82 13 13 13 13-5.82 13-13-5.82-13-13-13zm0 20c-3.866 0-7-3.134-7-7s3.134-7 7-7 7 3.134 7 7-3.134 7-7 7z"
          fill="var(--icon-strong-base)"
        />
        <path
          data-slot="logo-wordmark-d"
          d="M140 4v33M140 24c0-7.18 5.82-13 13-13s13 5.82 13 13-5.82 13-13 13-13-5.82-13-13z"
          stroke="var(--icon-strong-base)"
          stroke-width="5"
          stroke-linecap="round"
        />
        <path
          data-slot="logo-wordmark-e"
          d="M180 24h-13m13 0c0-7.18-5.82-13-13-13s-13 5.82-13 13 5.82 13 13 13c5.02 0 9.39-2.84 11.57-7"
          stroke="var(--icon-strong-base)"
          stroke-width="5"
          stroke-linecap="round"
        />
      </g>
    </svg>
  )
}
