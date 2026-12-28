// tests/web/smoke.test.tsx
import { render, screen } from '@testing-library/react';
import Hero from '@/components/Hero';
import { landing } from '@/content/landing';

describe('Hero smoke test', () => {
  it('renders the hero heading', () => {
    render(<Hero />);

    const heading = screen.getByRole('heading', { level: 1 });
    expect(heading).toBeInTheDocument();
    expect(heading).toHaveTextContent(landing.hero.headline);
  });
});
