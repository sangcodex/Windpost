namespace Windpost
{
    public sealed partial class HuntTides
    {
        // A new stream may have reused revision numbers. Drop all local previews before its first frame.
        internal void ResetStream()
        {
            built=-1;
            uploaded=null;
            CloseBuilding();
            EndName();
            ClearPreview(false);
            foreach(var art in pieces.Values)art.Dispose();
            pieces.Clear();
        }
    }
}
