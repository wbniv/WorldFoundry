module Player where

import Foreign.C.Types

foreign import ccall unsafe "read_mailbox" readMailbox :: CInt -> IO CFloat
foreign import ccall unsafe "write_mailbox" writeMailbox :: CInt -> CFloat -> IO ()
foreign export ccall player :: IO CFloat

player :: IO CFloat
player = do
  raw <- readMailbox 1909
  writeMailbox 3024 raw
  pure 0
