/// <reference types="vite/client" />
declare module '*?scene' {
  import {FullSceneDescription} from '@motion-canvas/core';
  const description: FullSceneDescription;
  export default description;
}
