export interface Artist {
  id: string;
  name: string;
  realName: string;
  role: string;
  bio: string;
  image: string;
  year: string;
}

export const artists: Artist[] = [
  {
    id: 'miyagi',
    name: 'MiyaGi',
    realName: 'Азамат Кудзаев',
    role: 'Основатель / Артист',
    bio: 'Основатель лейбла Hajime Records. Один из самых влиятельных артистов русского хип-хопа. Его уникальный стиль сочетает рэп, регги и R&B, создавая неповторимое звучание, покорившее миллионы слушателей по всему миру.',
    image: 'https://images.unsplash.com/photo-1493225457124-a3eb161ffa5f?w=600&h=600&fit=crop',
    year: '2014',
  },
  {
    id: 'endshpiel',
    name: 'Эндшпиль',
    realName: 'Andy Panda',
    role: 'Сооснователь / Артист',
    bio: 'Сооснователь Hajime Records, известный также как Andy Panda. Мастер лирики и мелодии, его треки отличаются глубокими текстами и атмосферным звучанием. Вместе с MiyaGi создал культовый дуэт.',
    image: 'https://images.unsplash.com/photo-1516450360452-9312f5e86fc7?w=600&h=600&fit=crop',
    year: '2014',
  },
  {
    id: 'tumaniyo',
    name: 'TumaniYO',
    realName: 'TumaniYO',
    role: 'Артист',
    bio: 'Яркий представитель лейбла с уникальным вокалом и подачей. Известен своими хитами и коллаборациями с MiyaGi и Эндшпилем. Привносит свежую энергию и новое звучание в каждый трек.',
    image: 'https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=600&h=600&fit=crop',
    year: '2016',
  },
  {
    id: 'kadi',
    name: 'KADI',
    realName: 'KADI',
    role: 'Артист',
    bio: 'Талантливый артист Hajime Records, чья музыка отличается эмоциональной глубиной и мелодичностью. Его треки находят отклик у слушателей благодаря искренности и неповторимому стилю.',
    image: 'https://images.unsplash.com/photo-1598488035139-bdbb2231ce04?w=600&h=600&fit=crop',
    year: '2017',
  },
  {
    id: 'namo',
    name: 'Намо Миниган',
    realName: 'Намо Миниган',
    role: 'Артист',
    bio: 'Один из самых ярких артистов лейбла, известный мощной подачей и харизмой. Его музыка сочетает агрессивный флоу с мелодичными припевами, создавая запоминающиеся композиции.',
    image: 'https://images.unsplash.com/photo-1508700115892-45ecd05ae2ad?w=600&h=600&fit=crop',
    year: '2015',
  },
  {
    id: 'brick-bazuka',
    name: 'Brick Bazuka',
    realName: 'Brick Bazuka',
    role: 'Артист',
    bio: 'Артист с неповторимым стилем и энергией. Brick Bazuka привносит свою уникальную эстетику в музыку Hajime, расширяя границы звучания лейбла и привлекая новую аудиторию.',
    image: 'https://images.unsplash.com/photo-1459749411175-04bf5292ceea?w=600&h=600&fit=crop',
    year: '2016',
  },
];
